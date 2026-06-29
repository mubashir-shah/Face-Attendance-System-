"""
Face Recognition Service
Face Attendance System

Handles face detection, encoding, comparison, and real-time recognition using
the face_recognition library (dlib-based, HOG model for CPU performance).
"""
import os
import numpy as np
import logging
import time
from datetime import datetime

try:
    import cv2
    import face_recognition
    HAS_FACE_RECOG = True
except ImportError:
    HAS_FACE_RECOG = False
    print("WARNING: face_recognition or cv2 not found. Recognition features will be disabled.")

# Dummy constants if libraries are missing
if not HAS_FACE_RECOG:
    class DummyCV2:
        def __getattr__(self, name): return lambda *args, **kwargs: None
    cv2 = DummyCV2()
from config import Config

logger = logging.getLogger(__name__)


class FaceService:
    """Service for face detection, encoding, and recognition."""
    
    def __init__(self):
        self.tolerance = Config.FACE_RECOGNITION_TOLERANCE
        self.model = Config.FACE_RECOGNITION_MODEL
        self.jitters = Config.FACE_ENCODING_JITTERS
        self.known_encodings = []
        self.known_user_ids = []
        self.known_names = []
        self._loaded = False
    
    def load_known_faces(self, users):
        """
        Load all registered face encodings into memory for fast comparison.
        Should be called at startup and when users are added/updated.
        """
        self.known_encodings = []
        self.known_user_ids = []
        self.known_names = []
        
        for user in users:
            if user.face_encoding is not None and user.status == 'active':
                self.known_encodings.append(np.array(user.face_encoding))
                self.known_user_ids.append(user.id)
                self.known_names.append(user.full_name)
        
        self._loaded = True
        logger.info(f"Loaded {len(self.known_encodings)} face encodings into memory.")
    
    def encode_face_from_image(self, image_path):
        """
        Extract face encoding from an image file.
        Returns (encoding, success, message).
        """
        try:
            if not HAS_FACE_RECOG:
                return None, False, "Face recognition library is not installed."
            
            if not os.path.exists(image_path):
                return None, False, "Image file not found."
            
            image = face_recognition.load_image_file(image_path)
            face_locations = face_recognition.face_locations(image, model=self.model)
            
            if len(face_locations) == 0:
                return None, False, "No face detected in the image. Please try again with a clearer photo."
            
            if len(face_locations) > 1:
                return None, False, "Multiple faces detected. Please use an image with only one face."
            
            encodings = face_recognition.face_encodings(
                image, face_locations, num_jitters=self.jitters
            )
            
            if len(encodings) == 0:
                return None, False, "Could not encode the face. Please try a different image."
            
            return encodings[0].tolist(), True, "Face encoded successfully."
        
        except Exception as e:
            logger.error(f"Error encoding face: {str(e)}")
            return None, False, f"Error processing image: {str(e)}"
    
    def encode_face_from_frame(self, frame):
        """
        Extract face encoding from a camera frame (numpy array).
        Returns (encoding, face_location, success, message).
        """
        try:
            if not HAS_FACE_RECOG:
                return None, None, False, "Face recognition library is not installed."
            
            # Convert BGR (OpenCV) to RGB (face_recognition)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Resize frame for faster processing
            small_frame = cv2.resize(rgb_frame, (0, 0), fx=0.5, fy=0.5)
            
            face_locations = face_recognition.face_locations(small_frame, model=self.model)
            
            if len(face_locations) == 0:
                return None, None, False, "No face detected."
            
            # Use the first (largest) face
            encodings = face_recognition.face_encodings(small_frame, face_locations)
            
            if len(encodings) == 0:
                return None, None, False, "Could not encode face."
            
            # Scale face location back to original size
            top, right, bottom, left = face_locations[0]
            face_location = (top * 2, right * 2, bottom * 2, left * 2)
            
            return encodings[0].tolist(), face_location, True, "Face encoded."
        
        except Exception as e:
            logger.error(f"Error encoding face from frame: {str(e)}")
            return None, None, False, str(e)
    
    def recognize_faces_in_frame(self, frame):
        """
        Detect and recognize all faces in a camera frame.
        Returns list of dicts: [{user_id, name, confidence, location}, ...]
        """
        results = []
        
        try:
            if not HAS_FACE_RECOG:
                return results
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Resize for faster processing
            small_frame = cv2.resize(rgb_frame, (0, 0), fx=0.5, fy=0.5)
            
            face_locations = face_recognition.face_locations(small_frame, model=self.model)
            face_encodings = face_recognition.face_encodings(small_frame, face_locations)
            
            for i, face_encoding in enumerate(face_encodings):
                # Scale location back to original size
                top, right, bottom, left = face_locations[i]
                location = (top * 2, right * 2, bottom * 2, left * 2)
                
                if len(self.known_encodings) == 0:
                    results.append({
                        'user_id': None,
                        'name': 'Unknown',
                        'confidence': 0.0,
                        'location': location
                    })
                    continue
                
                # Compare with known faces
                face_distances = face_recognition.face_distance(
                    self.known_encodings, face_encoding
                )
                
                best_match_idx = np.argmin(face_distances)
                best_distance = face_distances[best_match_idx]
                confidence = max(0.0, 1.0 - best_distance)
                
                if best_distance <= self.tolerance:
                    results.append({
                        'user_id': self.known_user_ids[best_match_idx],
                        'name': self.known_names[best_match_idx],
                        'confidence': confidence,
                        'location': location
                    })
                else:
                    results.append({
                        'user_id': None,
                        'name': 'Unknown',
                        'confidence': confidence,
                        'location': location
                    })
        
        except Exception as e:
            logger.error(f"Error recognizing faces: {str(e)}")
        
        return results
    
    def draw_results_on_frame(self, frame, results):
        """Draw bounding boxes and name labels on the frame."""
        for result in results:
            top, right, bottom, left = result['location']
            name = result['name']
            confidence = result['confidence']
            
            if result['user_id'] is not None:
                # Known person - green box
                color = (0, 200, 0)
                label = f"{name} ({confidence:.0%})"
            else:
                # Unknown person - red box
                color = (0, 0, 200)
                label = f"Unknown ({confidence:.0%})"
            
            # Draw bounding box
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Draw label background
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)[0]
            cv2.rectangle(
                frame,
                (left, bottom),
                (left + label_size[0] + 10, bottom + label_size[1] + 16),
                color,
                cv2.FILLED
            )
            
            # Draw label text
            cv2.putText(
                frame, label,
                (left + 5, bottom + label_size[1] + 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 1
            )
        
        return frame
    
    def save_unknown_face(self, frame, location):
        """Save an unknown face crop to the unknown faces folder."""
        try:
            top, right, bottom, left = location
            # Add padding
            padding = 30
            h, w = frame.shape[:2]
            top = max(0, top - padding)
            left = max(0, left - padding)
            bottom = min(h, bottom + padding)
            right = min(w, right + padding)
            
            face_crop = frame[top:bottom, left:right]
            
            filename = f"unknown_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
            filepath = os.path.join(Config.UNKNOWN_FACES_FOLDER, filename)
            os.makedirs(Config.UNKNOWN_FACES_FOLDER, exist_ok=True)
            cv2.imwrite(filepath, face_crop)
            
            return filepath, True
        except Exception as e:
            logger.error(f"Error saving unknown face: {str(e)}")
            return None, False


# Global face service instance
face_service = FaceService()
