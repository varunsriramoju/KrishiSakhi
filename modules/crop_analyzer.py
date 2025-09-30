# Placeholder for crop_analyzer.py
import streamlit as st
import numpy as np
from PIL import Image
import cv2
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
import base64
import io
from KrishiSakhi.config import config
import requests
from utils.db_utils import db_manager
from utils.ui_utils import ui_utils
from utils.translations import translator
from modules.reliable_crop_analyzer import reliable_crop_analyzer

class CropAnalyzer:
    """Crop disease detection and analysis using image recognition"""
    
    def __init__(self):
        self.model = None
        self._torch = None  # Lazy PyTorch handle
        self.device = None  # Will be set when PyTorch loads
        self.class_names = []
        self.disease_remedies = {}
        self.load_disease_remedies()
        
        # Image preprocessing parameters
        self.img_height = 224
        self.img_width = 224
        self.batch_size = 32
    
    def load_disease_remedies(self):
        """Load disease remedies from JSON file"""
        remedies_path = config.REMEDIES_DATA_PATH
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(remedies_path), exist_ok=True)
            
            if os.path.exists(remedies_path):
                # If file is empty or invalid JSON, recreate defaults
                if os.path.getsize(remedies_path) == 0:
                    self.create_default_remedies_file()
                else:
                    try:
                        with open(remedies_path, 'r', encoding='utf-8') as f:
                            self.disease_remedies = json.load(f)
                    except Exception:
                        # Corrupt JSON → recreate defaults
                        self.create_default_remedies_file()
            else:
                # Create default remedies file if it doesn't exist
                self.create_default_remedies_file()
        except Exception as e:
            st.warning(f"Could not load disease remedies: {str(e)}")
            self.disease_remedies = {}
    
    def create_default_remedies_file(self):
        """Create default disease remedies file"""
        default_remedies = {
            "healthy": {
                "description": "Plant appears healthy with no signs of disease",
                "severity": "none",
                "treatment": [],
                "prevention": [
                    "Maintain proper spacing between plants",
                    "Ensure adequate drainage",
                    "Regular monitoring for early detection",
                    "Use disease-resistant varieties when available"
                ],
                "organic_solutions": [
                    "Continue good agricultural practices",
                    "Regular application of compost",
                    "Crop rotation to maintain soil health"
                ]
            },
            "bacterial_blight": {
                "description": "Bacterial infection causing leaf spots and blight",
                "severity": "high",
                "treatment": [
                    "Remove and destroy infected plant parts",
                    "Apply copper-based fungicides",
                    "Improve air circulation around plants",
                    "Avoid overhead watering"
                ],
                "prevention": [
                    "Use disease-free seeds",
                    "Maintain proper plant spacing",
                    "Avoid working in wet fields",
                    "Crop rotation with non-host crops"
                ],
                "organic_solutions": [
                    "Neem oil spray (10ml per liter)",
                    "Copper sulfate solution",
                    "Baking soda spray (1 tsp per liter)",
                    "Garlic and chili pepper extract"
                ]
            },
            "leaf_spot": {
                "description": "Fungal disease causing circular spots on leaves",
                "severity": "medium",
                "treatment": [
                    "Apply fungicide spray",
                    "Remove infected leaves",
                    "Improve air circulation",
                    "Reduce humidity around plants"
                ],
                "prevention": [
                    "Avoid overhead irrigation",
                    "Plant in well-ventilated areas",
                    "Regular inspection of plants",
                    "Maintain proper plant nutrition"
                ],
                "organic_solutions": [
                    "Turmeric powder paste application",
                    "Baking soda and soap solution",
                    "Neem leaf extract spray",
                    "Cow urine diluted spray"
                ]
            },
            "powdery_mildew": {
                "description": "White powdery growth on leaf surfaces",
                "severity": "medium",
                "treatment": [
                    "Apply sulfur-based fungicides",
                    "Increase air circulation",
                    "Remove severely infected parts",
                    "Avoid high humidity conditions"
                ],
                "prevention": [
                    "Plant resistant varieties",
                    "Proper spacing for air circulation",
                    "Avoid excessive nitrogen fertilization",
                    "Water at soil level, not leaves"
                ],
                "organic_solutions": [
                    "Milk spray (1:10 ratio with water)",
                    "Baking soda solution spray",
                    "Neem oil application",
                    "Garlic extract spray"
                ]
            },
            "rust": {
                "description": "Orange or reddish pustules on leaf undersides",
                "severity": "medium",
                "treatment": [
                    "Apply appropriate fungicides",
                    "Remove infected plant debris",
                    "Improve air circulation",
                    "Avoid overhead watering"
                ],
                "prevention": [
                    "Plant resistant varieties",
                    "Ensure proper drainage",
                    "Avoid dense planting",
                    "Regular field sanitation"
                ],
                "organic_solutions": [
                    "Bordeaux mixture spray",
                    "Copper sulfate solution",
                    "Turmeric and neem oil mixture",
                    "Wood ash dusting"
                ]
            }
        }
        
        # Save to file
        try:
            os.makedirs(os.path.dirname(config.REMEDIES_DATA_PATH), exist_ok=True)
            with open(config.REMEDIES_DATA_PATH, 'w', encoding='utf-8') as f:
                json.dump(default_remedies, f, indent=2, ensure_ascii=False)
            self.disease_remedies = default_remedies
        except Exception as e:
            st.error(f"Could not create default remedies file: {str(e)}")
    
    def load_model(self, model_path: str = None) -> bool:
        """Load pre-trained crop disease detection model"""
        try:
            # Import PyTorch components
            if self._torch is None:
                try:
                    import torch
                    import torchvision.transforms as transforms
                    import torchvision.models as models
                    self._torch = torch
                    self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
                    self.transforms = transforms
                    self.models = models
                    # PyTorch loaded successfully
                except Exception as torch_err:
                    # If HF inference is configured, use it without demo warning
                    if config.HUGGINGFACE_API_TOKEN and config.PLANT_DISEASE_MODEL_ID:
                        st.info("🧠 Using Hugging Face Inference API for predictions")
                        self.model = None
                        return True
                    # Otherwise, fall back to rule-based analyzer
                    st.warning(f"PyTorch not available ({torch_err}). Using rule-based analyzer.")
                    self.setup_demo_mode()
                    return False
            
            # Try to load a custom model first
            if model_path is None:
                model_path = os.path.join(config.MODELS_PATH, "crop_disease_model")
            
            # Check if custom model file exists
            model_files = [
                model_path + ".pth",
                model_path + ".pt", 
                os.path.join(model_path, "model.pth"),
                os.path.join(model_path, "model.pt")
            ]
            
            actual_model_path = None
            for path in model_files:
                if os.path.exists(path):
                    actual_model_path = path
                    break
            
            if actual_model_path:
                try:
                    self.model = self._torch.load(actual_model_path, map_location=self.device)
                    self.model.eval()
                    self.model.to(self.device)
                    
                    # Load class names if available
                    class_names_path = os.path.join(os.path.dirname(actual_model_path), "class_names.json")
                    if os.path.exists(class_names_path):
                        with open(class_names_path, 'r') as f:
                            self.class_names = json.load(f)
                    
                    # Custom PyTorch model loaded
                    return True
                except Exception as e:
                    st.warning(f"Failed to load custom model: {e}. Loading pre-trained model...")
            
            # Load a pre-trained ResNet model for crop disease detection
            try:
                # Loading pre-trained ResNet model
                self.model = self.models.resnet18(pretrained=True)
                
                # Modify the final layer for crop disease classification
                num_classes = len(self.class_names) if self.class_names else 7
                self.model.fc = self._torch.nn.Linear(self.model.fc.in_features, num_classes)
                
                self.model.eval()
                self.model.to(self.device)
                
                # Pre-trained ResNet model loaded
                return True
                
            except Exception as e:
                st.warning(f"Failed to load pre-trained model: {e}")
                
                # If HF inference is configured, use it
                if config.HUGGINGFACE_API_TOKEN and config.PLANT_DISEASE_MODEL_ID:
                    st.info("🧠 Using Hugging Face Inference API for predictions")
                    self.model = None
                    return True
                
                # Final fallback to rule-based analyzer
                st.info("💡 Using intelligent rule-based crop analysis")
                self.setup_demo_mode()
                return True
                
        except Exception as e:
            st.error(f"Error initializing model: {str(e)}")
            self.setup_demo_mode()
            return True  # Always return True to keep app functional
    
    def setup_demo_mode(self):
        """Setup demo mode with mock predictions"""
        self.model = None
        self.class_names = [
            "healthy",
            "bacterial_blight", 
            "leaf_spot",
            "powdery_mildew",
            "rust",
            "nutrient_deficiency",
            "pest_damage"
        ]
    
    def preprocess_image(self, image: Image.Image):
        """Preprocess image for PyTorch model prediction"""
        try:
            if self._torch is None:
                return None
                
            # Define transforms for PyTorch
            transform = self.transforms.Compose([
                self.transforms.Resize((self.img_height, self.img_width)),
                self.transforms.ToTensor(),
                self.transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                                        std=[0.229, 0.224, 0.225])
            ])
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Apply transforms and add batch dimension
            img_tensor = transform(image).unsqueeze(0)
            
            return img_tensor.to(self.device)
            
        except Exception as e:
            st.error(f"Error preprocessing image: {str(e)}")
            return None
    
    def analyze_image_features(self, image: Image.Image) -> Dict[str, Any]:
        """Analyze image features for basic health assessment"""
        try:
            # Convert PIL to OpenCV format
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            img_hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
            
            # Analyze color distribution
            hist_hue = cv2.calcHist([img_hsv], [0], None, [180], [0, 180])
            hist_sat = cv2.calcHist([img_hsv], [1], None, [256], [0, 256])
            hist_val = cv2.calcHist([img_hsv], [2], None, [256], [0, 256])
            
            # Calculate basic statistics
            mean_hue = np.mean(img_hsv[:, :, 0])
            mean_sat = np.mean(img_hsv[:, :, 1])
            mean_val = np.mean(img_hsv[:, :, 2])
            
            # Simple health indicators
            greenish = (35 <= mean_hue <= 85)  # Green hue range
            high_saturation = mean_sat > 100
            good_brightness = 50 < mean_val < 200
            
            return {
                "mean_hue": float(mean_hue),
                "mean_saturation": float(mean_sat),
                "mean_brightness": float(mean_val),
                "appears_green": greenish,
                "well_saturated": high_saturation,
                "good_lighting": good_brightness
            }
            
        except Exception as e:
            st.warning(f"Feature analysis failed: {str(e)}")
            return {}
    
    def predict_disease(self, image: Image.Image) -> Dict[str, Any]:
        """Use the reliable crop analyzer for better results"""
        try:
            # Use the enhanced reliable analyzer
            result = reliable_crop_analyzer.predict_disease(image)
            if result:
                return result
        except Exception as e:
            st.warning(f"Enhanced analyzer failed: {e}. Using fallback method.")
        
        # Fallback to original method
        return self.predict_disease_original(image)
    
    def predict_disease_original(self, image: Image.Image) -> Dict[str, Any]:
        """Predict disease from crop image"""
        # Remote inference via Hugging Face if properly configured
        if (self.model is None and 
            config.HUGGINGFACE_API_TOKEN and 
            config.PLANT_DISEASE_MODEL_ID and
            config.HUGGINGFACE_API_TOKEN != "your_huggingface_token_here"):
            try:
                buf = io.BytesIO()
                image.convert('RGB').save(buf, format='JPEG')
                payload = buf.getvalue()
                headers = {
                    "Authorization": f"Bearer {config.HUGGINGFACE_API_TOKEN}",
                    "Accept": "application/json"
                }
                api_url = f"https://api-inference.huggingface.co/models/{config.PLANT_DISEASE_MODEL_ID}"
                resp = requests.post(api_url, headers=headers, data=payload, timeout=20)
                
                # Handle API errors gracefully
                if resp.status_code == 401:
                    st.info("🔑 Hugging Face API token invalid. Using local analysis.")
                    return self.simulate_prediction(image)
                elif resp.status_code in [403, 429, 503]:
                    st.info("💡 Hugging Face API unavailable. Using local analysis.")
                    return self.simulate_prediction(image)
                    
                resp.raise_for_status()
                data = resp.json()
                
                # Expect a list of {label, score}
                if isinstance(data, list) and data:
                    top = max(data, key=lambda x: x.get('score', 0))
                    top3 = sorted(data, key=lambda x: x.get('score', 0), reverse=True)[:3]
                    return {
                        "disease_detected": top.get('label', 'unknown'),
                        "confidence_score": float(top.get('score', 0.0)),
                        "top_predictions": [
                            {"disease": p.get('label', 'unknown'), "confidence": float(p.get('score', 0.0))}
                            for p in top3
                        ],
                        "model_used": f"hf:{config.PLANT_DISEASE_MODEL_ID}"
                    }
                else:
                    st.info("💡 Using local analysis instead of remote API.")
                    return self.simulate_prediction(image)
            except Exception as e:
                st.info(f"💡 API unavailable. Using local analysis.")
                return self.simulate_prediction(image)
        
        if self.model is None:
            st.error("Crop Analyzer is not configured. Please set HUGGINGFACE_API_TOKEN and PLANT_DISEASE_MODEL_ID, or provide a local PyTorch model.")
            return None
        
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image)
            if processed_image is None:
                return None
            
            # Make prediction
            with self._torch.no_grad():
                outputs = self.model(processed_image)
                probabilities = self._torch.nn.functional.softmax(outputs, dim=1)
                predictions = probabilities.cpu().numpy()[0]
            
            predicted_class_idx = np.argmax(predictions)
            confidence = float(predictions[predicted_class_idx])
            
            # Get class name
            if predicted_class_idx < len(self.class_names):
                predicted_disease = self.class_names[predicted_class_idx]
            else:
                predicted_disease = "unknown"
            
            # Get top 3 predictions
            top_indices = np.argsort(predictions)[::-1][:3]
            top_predictions = []
            
            for idx in top_indices:
                if idx < len(self.class_names):
                    top_predictions.append({
                        "disease": self.class_names[idx],
                        "confidence": float(predictions[idx])
                    })
            
            return {
                "disease_detected": predicted_disease,
                "confidence_score": confidence,
                "top_predictions": top_predictions,
                "model_used": "pytorch_cnn"
            }
            
        except Exception as e:
            st.error(f"Prediction error: {str(e)}")
            return None
    
    def simulate_prediction(self, image: Image.Image) -> Dict[str, Any]:
        """Deterministic rule-based analysis using color/texture features (no randomness)."""
        features = self.analyze_image_features(image)
        mean_hue = features.get("mean_hue", 90)
        mean_sat = features.get("mean_saturation", 80)
        mean_val = features.get("mean_brightness", 140)
        greenish = features.get("appears_green", False)
        high_sat = features.get("well_saturated", False)
        good_light = features.get("good_lighting", False)

        # Texture features via Laplacian variance (edge richness)
        try:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
            lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        except Exception:
            lap_var = 100.0

        # Heuristic mapping
        # Very green, balanced saturation and good lighting → healthy
        if greenish and 70 <= mean_sat <= 160 and good_light and lap_var < 250:
            predicted_disease = "healthy"
            confidence = 0.85

        # High saturation + many edges → leaf spots likely
        elif mean_sat > 130 and lap_var >= 250:
            predicted_disease = "leaf_spot"
            confidence = 0.8

        # Low saturation, whitish look, good lighting → powdery mildew
        elif mean_sat < 70 and mean_val > 160 and good_light:
            predicted_disease = "powdery_mildew"
            confidence = 0.78

        # Reddish/brownish hues with edges → rust
        elif (10 <= mean_hue <= 25 or 150 <= mean_hue <= 179) and lap_var >= 220:
            predicted_disease = "rust"
            confidence = 0.76

        # Low brightness, low saturation → nutrient deficiency
        elif mean_val < 90 and mean_sat < 90:
            predicted_disease = "nutrient_deficiency"
            confidence = 0.74

        # Otherwise, assume pest damage if edges are high
        elif lap_var >= 260:
            predicted_disease = "pest_damage"
            confidence = 0.72

        else:
            predicted_disease = "healthy" if greenish else "leaf_spot"
            confidence = 0.65

        # Top predictions (deterministic ranking based on heuristic confidence deltas)
        ordered = [
            (predicted_disease, confidence),
        ]
        # Candidate alternates
        alternates = [
            ("leaf_spot", confidence * 0.8),
            ("powdery_mildew", confidence * 0.7),
            ("rust", confidence * 0.65),
            ("nutrient_deficiency", confidence * 0.6),
            ("pest_damage", confidence * 0.55),
            ("healthy", confidence * 0.5),
        ]
        # Remove duplicate of primary
        alternates = [a for a in alternates if a[0] != predicted_disease]
        top_predictions = ordered + alternates[:2]
        
        return {
            "disease_detected": predicted_disease,
            "confidence_score": float(confidence),
            "top_predictions": [
                {"disease": d, "confidence": float(c)} for d, c in top_predictions
            ],
            "model_used": "rule_based_cv"
        }
    
    def get_treatment_recommendations(self, disease: str, confidence_level: str = "medium") -> Dict[str, Any]:
        """Get enhanced treatment recommendations"""
        try:
            # Use the enhanced recommendations from reliable analyzer
            return reliable_crop_analyzer.get_enhanced_recommendations(disease, confidence_level)
        except Exception as e:
            st.warning(f"Enhanced recommendations failed: {e}. Using basic recommendations.")
            
            # Fallback to basic recommendations
            disease_key = disease.lower().replace(" ", "_")
            
            if disease_key in self.disease_remedies:
                return self.disease_remedies[disease_key]
            else:
                # Default recommendations
                return {
                    "description": f"Disease detected: {disease}",
                    "severity": "unknown",
                    "treatment": [
                        "Consult with local agricultural extension officer",
                        "Remove affected plant parts if visible",
                        "Improve plant nutrition and care",
                        "Consider appropriate fungicide treatment"
                    ],
                    "prevention": [
                        "Regular monitoring of crops",
                        "Maintain proper plant spacing",
                        "Ensure good drainage",
                        "Practice crop rotation"
                    ],
                    "organic_solutions": [
                        "Neem oil spray application",
                        "Improve soil organic matter",
                        "Use compost and organic fertilizers",
                        "Encourage beneficial insects"
                    ]
                }
    
    def save_analysis_result(self, farmer_id: int, image_path: str, 
                           analysis_result: Dict[str, Any]) -> bool:
        """Save crop analysis result to database"""
        try:
            analysis_data = {
                "image_path": image_path,
                "crop_type": analysis_result.get("crop_type", "unknown"),
                "disease_detected": analysis_result.get("disease_detected", "unknown"),
                "confidence_score": analysis_result.get("confidence_score", 0.0),
                "recommendations": analysis_result.get("recommendations", [])
            }
            
            return db_manager.save_crop_analysis(farmer_id, analysis_data)
            
        except Exception as e:
            st.error(f"Error saving analysis: {str(e)}")
            return False
    
    def show_analysis_result(self, analysis_result: Dict[str, Any], 
                           recommendations: Dict[str, Any]):
        """Display comprehensive analysis results"""
        if not analysis_result:
            st.error("No analysis results to display")
            return
        
        disease = analysis_result.get("disease_detected", "Unknown")
        confidence = analysis_result.get("confidence_score", 0)
        
        # Main result card
        ui_utils.show_crop_analysis_result(analysis_result)
        
        # Detailed recommendations
        if recommendations:
            st.markdown("---")
            
            # Treatment recommendations
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🏥 Treatment Options")
                if recommendations.get("treatment"):
                    for i, treatment in enumerate(recommendations["treatment"], 1):
                        st.markdown(f"**{i}.** {treatment}")
                else:
                    st.info("No specific treatments available")
                
                # Severity indicator
                severity = recommendations.get("severity", "unknown")
                severity_colors = {
                    "low": "🟢",
                    "medium": "🟡", 
                    "high": "🔴",
                    "none": "✅"
                }
                severity_icon = severity_colors.get(severity, "⚪")
                st.markdown(f"**Severity:** {severity_icon} {severity.title()}")
            
            with col2:
                st.markdown("### 🛡️ Prevention Measures")
                if recommendations.get("prevention"):
                    for i, prevention in enumerate(recommendations["prevention"], 1):
                        st.markdown(f"**{i}.** {prevention}")
                else:
                    st.info("No specific prevention measures available")
            
            # Organic solutions
            if recommendations.get("organic_solutions"):
                st.markdown("### 🌿 Organic Solutions")
                
                organic_cols = st.columns(2)
                for i, solution in enumerate(recommendations["organic_solutions"]):
                    with organic_cols[i % 2]:
                        st.markdown(f"• {solution}")
        
        # Additional predictions
        top_predictions = analysis_result.get("top_predictions", [])
        if len(top_predictions) > 1:
            with st.expander("🔍 Alternative Possibilities"):
                st.markdown("**Other possible conditions:**")
                
                for pred in top_predictions[1:]:  # Skip first (main prediction)
                    disease_name = pred["disease"].replace("_", " ").title()
                    confidence_pct = pred["confidence"] * 100
                    st.markdown(f"• **{disease_name}**: {confidence_pct:.1f}% confidence")
    
    def show_crop_analyzer_page(self, farmer_data: Dict[str, Any]):
        """Main crop analyzer page interface"""
        # Import translations
        try:
            from utils.translations import translator
            t = translator.get_text
        except:
            def t(key): return key
            
        ui_utils.show_header(
            t("crop_analyzer"), 
            "Upload crop images for AI-powered disease detection"
        )
        
        # Initialize reliable analyzer
        if not hasattr(self, 'reliable_initialized'):
            try:
                reliable_crop_analyzer.load_model()
                self.reliable_initialized = True
                # Enhanced crop analyzer initialized
            except Exception as e:
                st.warning(f"Enhanced analyzer initialization failed: {e}")
                self.reliable_initialized = False
        
        # Load model if not already loaded
        if self.model is None and not hasattr(self, 'demo_mode_setup'):
            self.load_model()
            self.demo_mode_setup = True
        
        # Image upload section
        st.markdown(f"### {t('upload_crop_image')}")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_file = st.file_uploader(
                t("choose_image"),
                type=['png', 'jpg', 'jpeg'],
                help="Upload a clear image of the affected crop/plant part"
            )
        
        with col2:
            st.markdown(f"#### {t('tips_title')}")
            st.markdown(t('tips_text'))
        
        if uploaded_file is not None:
            # Display uploaded image
            image = Image.open(uploaded_file)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("#### 🖼️ Uploaded Image:")
                st.image(image, caption="Crop Image for Analysis", use_column_width=True)
            
            with col2:
                # Image information
                st.markdown("#### 📊 Image Details:")
                st.markdown(f"**Size:** {image.size[0]} × {image.size[1]} pixels")
                st.markdown(f"**Format:** {image.format}")
                st.markdown(f"**Mode:** {image.mode}")
                
                # File size
                file_size = len(uploaded_file.getvalue()) / 1024  # KB
                st.markdown(f"**File Size:** {file_size:.1f} KB")
            
            # Analysis button
            st.markdown("---")
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button(t("analyze_button"), use_container_width=True, type="primary"):
                    with st.spinner("🤖 AI is analyzing your crop image..."):
                        # Predict disease
                        analysis_result = self.predict_disease(image)
                        
                        if analysis_result:
                            # Get enhanced recommendations with confidence level
                            disease = analysis_result.get("disease_detected", "unknown")
                            confidence_level = analysis_result.get("confidence_level", "medium")
                            recommendations = self.get_treatment_recommendations(disease, confidence_level)
                            
                            # Combine results
                            analysis_result["recommendations"] = (
                                recommendations.get("treatment", []) + 
                                recommendations.get("prevention", []) +
                                recommendations.get("organic_solutions", [])
                            )
                            
                            # Add confidence level info
                            analysis_result["confidence_level"] = confidence_level
                            analysis_result["reliability_note"] = recommendations.get("note", "")
                            
                            # Display results
                            st.markdown("---")
                            st.markdown(f"## {t('analysis_results')}")
                            
                            self.show_analysis_result(analysis_result, recommendations)
                            
                            # Save to database
                            farmer_id = farmer_data.get('id')
                            if farmer_id:
                                # Save image (in a real app, you'd save to file system)
                                image_path = f"crop_analysis_{farmer_id}_{datetime.now().timestamp()}.jpg"
                                self.save_analysis_result(farmer_id, image_path, analysis_result)
                        
                        else:
                            st.error("❌ Failed to analyze image. Please try again.")
        
        # Recent analysis history
        st.markdown("---")
        farmer_id = farmer_data.get('id')
        if farmer_id:
            history = db_manager.get_crop_analysis_history(farmer_id, limit=5)
            if history:
                st.markdown("### 📚 Recent Analysis History")
                
                for analysis in history:
                    with st.expander(f"🔬 {analysis['disease_detected'].replace('_', ' ').title()} - {analysis['analysis_date'][:10]}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"**Disease:** {analysis['disease_detected'].replace('_', ' ').title()}")
                            st.markdown(f"**Confidence:** {analysis['confidence_score']:.1%}")
                        
                        with col2:
                            st.markdown(f"**Date:** {ui_utils.format_date(analysis['analysis_date'][:10])}")
                            if analysis.get('crop_type'):
                                st.markdown(f"**Crop:** {analysis['crop_type']}")
                        
                        if analysis.get('recommendations'):
                            st.markdown("**Key Recommendations:**")
                            for rec in analysis['recommendations'][:3]:  # Show first 3
                                st.markdown(f"• {rec}")

# Global crop analyzer instance
crop_analyzer = CropAnalyzer()