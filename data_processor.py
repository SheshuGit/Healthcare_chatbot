import os
import pandas as pd
import PyPDF2
from docx import Document
from typing import List, Dict, Any
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self):
        self.config = Config()
        self.supported_formats = self.config.SUPPORTED_FORMATS
        
    def process_file(self, file_path: str) -> Dict[str, Any]:
        """Process a single file and extract text content"""
        try:
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.pdf':
                return self._process_pdf(file_path)
            elif file_ext == '.txt':
                return self._process_txt(file_path)
            elif file_ext == '.docx':
                return self._process_docx(file_path)
            elif file_ext in ['.csv', '.xlsx']:
                return self._process_tabular(file_path)
            else:
                logger.warning(f"Unsupported file format: {file_ext}")
                return None
                
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return None
    
    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {str(e)}")
            
        return {
            'file_path': file_path,
            'file_type': 'pdf',
            'content': text.strip(),
            'metadata': {
                'source': os.path.basename(file_path),
                'type': 'medical_document'
            }
        }
    
    def _process_txt(self, file_path: str) -> Dict[str, Any]:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as file:
                text = file.read()
                
        return {
            'file_path': file_path,
            'file_type': 'txt',
            'content': text.strip(),
            'metadata': {
                'source': os.path.basename(file_path),
                'type': 'medical_document'
            }
        }
    
    def _process_docx(self, file_path: str) -> Dict[str, Any]:
        """Extract text from DOCX file"""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            logger.error(f"Error reading DOCX {file_path}: {str(e)}")
            
        return {
            'file_path': file_path,
            'file_type': 'docx',
            'content': text.strip(),
            'metadata': {
                'source': os.path.basename(file_path),
                'type': 'medical_document'
            }
        }
    
    def _process_tabular(self, file_path: str) -> Dict[str, Any]:
        """Process CSV/Excel files and convert to text"""
        try:
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path)
            
            # Check if this is a Q&A format file (has 'prompt' and 'response' columns)
            if 'prompt' in df.columns and 'response' in df.columns:
                return self._process_qa_format(file_path, df)
            
            # Check if this is a medical dataset with interconnected data
            if any(col in df.columns for col in ['disease', 'symptom', 'precautions', 'severity_score', 'description']):
                return self._process_medical_datasets(file_path, df)
            
            # Convert DataFrame to text format for regular datasets
            text_content = f"Dataset: {os.path.basename(file_path)}\n\n"
            text_content += f"Shape: {df.shape[0]} rows, {df.shape[1]} columns\n\n"
            text_content += "Columns: " + ", ".join(df.columns.tolist()) + "\n\n"
            
            # Add sample data
            text_content += "Sample Data:\n"
            text_content += df.head(10).to_string(index=False)
            
            # Add summary statistics for numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                text_content += "\n\nSummary Statistics:\n"
                text_content += df[numeric_cols].describe().to_string()
            
            return {
                'file_path': file_path,
                'file_type': 'tabular',
                'content': text_content,
                'metadata': {
                    'source': os.path.basename(file_path),
                    'type': 'healthcare_dataset',
                    'shape': df.shape,
                    'columns': df.columns.tolist()
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing tabular file {file_path}: {str(e)}")
            return None
    
    def _process_qa_format(self, file_path: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Process Q&A format CSV files"""
        try:
            # Create a comprehensive text content from Q&A pairs
            text_content = f"Medical Q&A Database: {os.path.basename(file_path)}\n\n"
            text_content += f"Total Q&A pairs: {len(df)}\n\n"
            
            # Add each Q&A pair
            for idx, row in df.iterrows():
                question = str(row['prompt']).strip()
                response = str(row['response']).strip()
                
                text_content += f"Q{idx+1}: {question}\n"
                text_content += f"A{idx+1}: {response}\n\n"
            
            return {
                'file_path': file_path,
                'file_type': 'qa_database',
                'content': text_content,
                'metadata': {
                    'source': os.path.basename(file_path),
                    'type': 'medical_qa_database',
                    'qa_pairs': len(df),
                    'columns': df.columns.tolist()
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing Q&A file {file_path}: {str(e)}")
            return None
    
    def _process_medical_datasets(self, file_path: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Process interconnected medical datasets"""
        try:
            filename = os.path.basename(file_path)
            text_content = f"Medical Dataset: {filename}\n\n"
            
            if 'disease' in df.columns and 'symptom' in df.columns:
                # Disease-symptom pairs
                text_content += f"Total disease-symptom pairs: {len(df)}\n\n"
                text_content += "Disease-Symptom Relationships:\n"
                for idx, row in df.iterrows():
                    disease = str(row['disease']).strip()
                    symptom = str(row['symptom']).strip()
                    text_content += f"- {disease}: {symptom}\n"
                
                return {
                    'file_path': file_path,
                    'file_type': 'disease_symptom_pairs',
                    'content': text_content,
                    'metadata': {
                        'source': filename,
                        'type': 'disease_symptom_database',
                        'pairs': len(df),
                        'columns': df.columns.tolist()
                    }
                }
            
            elif 'symptom' in df.columns and 'description' in df.columns:
                # Symptom descriptions
                text_content += f"Total symptom descriptions: {len(df)}\n\n"
                text_content += "Symptom Descriptions:\n"
                for idx, row in df.iterrows():
                    symptom = str(row['symptom']).strip()
                    description = str(row['description']).strip()
                    text_content += f"- {symptom}: {description}\n"
                
                return {
                    'file_path': file_path,
                    'file_type': 'symptom_descriptions',
                    'content': text_content,
                    'metadata': {
                        'source': filename,
                        'type': 'symptom_description_database',
                        'descriptions': len(df),
                        'columns': df.columns.tolist()
                    }
                }
            
            elif 'disease' in df.columns and 'precautions' in df.columns:
                # Disease precautions
                text_content += f"Total disease precautions: {len(df)}\n\n"
                text_content += "Disease Precautions:\n"
                for idx, row in df.iterrows():
                    disease = str(row['disease']).strip()
                    precautions = str(row['precautions']).strip()
                    text_content += f"- {disease}: {precautions}\n"
                
                return {
                    'file_path': file_path,
                    'file_type': 'disease_precautions',
                    'content': text_content,
                    'metadata': {
                        'source': filename,
                        'type': 'disease_precaution_database',
                        'precautions': len(df),
                        'columns': df.columns.tolist()
                    }
                }
            
            elif 'symptom' in df.columns and 'severity_score' in df.columns:
                # Symptom severity
                text_content += f"Total symptom severity scores: {len(df)}\n\n"
                text_content += "Symptom Severity Scores (1-5 scale):\n"
                for idx, row in df.iterrows():
                    symptom = str(row['symptom']).strip()
                    severity = str(row['severity_score']).strip()
                    text_content += f"- {symptom}: Severity {severity}\n"
                
                return {
                    'file_path': file_path,
                    'file_type': 'symptom_severity',
                    'content': text_content,
                    'metadata': {
                        'source': filename,
                        'type': 'symptom_severity_database',
                        'severity_scores': len(df),
                        'columns': df.columns.tolist()
                    }
                }
            
            else:
                # Fallback to regular tabular processing
                return self._process_regular_tabular(file_path, df)
                
        except Exception as e:
            logger.error(f"Error processing medical dataset {file_path}: {str(e)}")
            return None
    
    def _process_regular_tabular(self, file_path: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Process regular tabular data"""
        try:
            text_content = f"Dataset: {os.path.basename(file_path)}\n\n"
            text_content += f"Shape: {df.shape[0]} rows, {df.shape[1]} columns\n\n"
            text_content += "Columns: " + ", ".join(df.columns.tolist()) + "\n\n"
            
            # Add sample data
            text_content += "Sample Data:\n"
            text_content += df.head(10).to_string(index=False)
            
            # Add summary statistics for numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                text_content += "\n\nSummary Statistics:\n"
                text_content += df[numeric_cols].describe().to_string()
            
            return {
                'file_path': file_path,
                'file_type': 'tabular',
                'content': text_content,
                'metadata': {
                    'source': os.path.basename(file_path),
                    'type': 'healthcare_dataset',
                    'shape': df.shape,
                    'columns': df.columns.tolist()
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing regular tabular file {file_path}: {str(e)}")
            return None
    
    def process_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """Process all supported files in a directory"""
        processed_documents = []
        
        if not os.path.exists(directory_path):
            logger.error(f"Directory not found: {directory_path}")
            return processed_documents
        
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                file_ext = os.path.splitext(file)[1].lower()
                
                if file_ext in self.supported_formats:
                    logger.info(f"Processing file: {file_path}")
                    doc = self.process_file(file_path)
                    if doc and doc['content'].strip():
                        processed_documents.append(doc)
                    else:
                        logger.warning(f"Skipping empty file: {file_path}")
        
        logger.info(f"Processed {len(processed_documents)} documents")
        return processed_documents
    
    def create_sample_datasets(self):
        """Create sample healthcare datasets for demonstration"""
        os.makedirs(self.config.DATA_DIR, exist_ok=True)
        
        # Sample dataset 1: Medical conditions
        conditions_data = {
            'condition': ['Diabetes', 'Hypertension', 'Asthma', 'Arthritis', 'Depression'],
            'symptoms': [
                'Increased thirst, frequent urination, fatigue',
                'High blood pressure, headaches, dizziness',
                'Wheezing, shortness of breath, chest tightness',
                'Joint pain, stiffness, swelling',
                'Persistent sadness, loss of interest, fatigue'
            ],
            'treatment': [
                'Insulin therapy, diet management, exercise',
                'ACE inhibitors, lifestyle changes, monitoring',
                'Inhalers, avoiding triggers, regular checkups',
                'Pain management, physical therapy, anti-inflammatory drugs',
                'Therapy, medication, lifestyle changes'
            ]
        }
        pd.DataFrame(conditions_data).to_csv(f"{self.config.DATA_DIR}/medical_conditions.csv", index=False)
        
        # Sample dataset 2: Medications
        medications_data = {
            'medication': ['Metformin', 'Lisinopril', 'Albuterol', 'Ibuprofen', 'Sertraline'],
            'condition': ['Diabetes', 'Hypertension', 'Asthma', 'Pain/Inflammation', 'Depression'],
            'dosage': ['500mg twice daily', '10mg once daily', 'As needed', '400mg every 6 hours', '50mg once daily'],
            'side_effects': [
                'Nausea, diarrhea, metallic taste',
                'Dry cough, dizziness, fatigue',
                'Nervousness, tremors, rapid heartbeat',
                'Stomach upset, dizziness, drowsiness',
                'Nausea, insomnia, sexual dysfunction'
            ]
        }
        pd.DataFrame(medications_data).to_csv(f"{self.config.DATA_DIR}/medications.csv", index=False)
        
        # Sample dataset 3: Healthcare facilities
        facilities_data = {
            'facility_name': ['City General Hospital', 'Metro Health Center', 'Family Care Clinic', 'Specialty Medical Center', 'Urgent Care Plus'],
            'type': ['Hospital', 'Health Center', 'Clinic', 'Specialty Center', 'Urgent Care'],
            'services': [
                'Emergency, Surgery, Cardiology, Oncology',
                'Primary Care, Pediatrics, Women Health',
                'Family Medicine, Preventive Care',
                'Cardiology, Neurology, Orthopedics',
                'Minor Injuries, Illnesses, X-rays'
            ],
            'contact': [
                '555-0101',
                '555-0102', 
                '555-0103',
                '555-0104',
                '555-0105'
            ]
        }
        pd.DataFrame(facilities_data).to_csv(f"{self.config.DATA_DIR}/healthcare_facilities.csv", index=False)
        
        # Sample dataset 4: Medical procedures
        procedures_data = {
            'procedure': ['Blood Test', 'X-Ray', 'MRI Scan', 'Colonoscopy', 'Echocardiogram'],
            'purpose': [
                'Check blood sugar, cholesterol, cell counts',
                'Examine bones, chest, injuries',
                'Detailed imaging of soft tissues',
                'Screen for colon cancer, digestive issues',
                'Assess heart function and structure'
            ],
            'preparation': [
                'Fasting 8-12 hours before test',
                'Remove jewelry, wear comfortable clothes',
                'Remove all metal objects, lie still',
                'Clear liquid diet, bowel preparation',
                'No special preparation needed'
            ],
            'duration': ['5-10 minutes', '10-15 minutes', '30-60 minutes', '30-60 minutes', '30-45 minutes']
        }
        pd.DataFrame(procedures_data).to_csv(f"{self.config.DATA_DIR}/medical_procedures.csv", index=False)
        
        # Sample dataset 5: Emergency protocols
        emergency_data = {
            'emergency_type': ['Heart Attack', 'Stroke', 'Severe Allergic Reaction', 'Choking', 'Severe Bleeding'],
            'symptoms': [
                'Chest pain, shortness of breath, nausea',
                'Sudden weakness, speech problems, facial drooping',
                'Difficulty breathing, swelling, hives',
                'Inability to speak, blue lips, loss of consciousness',
                'Heavy bleeding, pale skin, rapid pulse'
            ],
            'immediate_action': [
                'Call 911, give aspirin if available, stay calm',
                'Call 911 immediately, note time of onset',
                'Use epinephrine if available, call 911',
                'Perform Heimlich maneuver, call 911',
                'Apply direct pressure, elevate if possible, call 911'
            ],
            'do_not_do': [
                'Do not drive yourself to hospital',
                'Do not wait to see if symptoms improve',
                'Do not give food or drink',
                'Do not perform if person is unconscious',
                'Do not remove embedded objects'
            ]
        }
        pd.DataFrame(emergency_data).to_csv(f"{self.config.DATA_DIR}/emergency_protocols.csv", index=False)
        
        logger.info("Sample healthcare datasets created successfully")

if __name__ == "__main__":
    processor = DataProcessor()
    processor.create_sample_datasets()
