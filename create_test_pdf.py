from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def create_medical_pdf():
    # Create PDF document
    doc = SimpleDocTemplate("test_medical_document.pdf", pagesize=letter)
    
    # Get styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
    )
    
    # Content
    content = []
    
    # Title
    content.append(Paragraph("MEDICAL INFORMATION DOCUMENT", title_style))
    content.append(Spacer(1, 12))
    
    # LCM Section
    content.append(Paragraph("Lymphocytic Choriomeningitis (LCM) - Risk Factors and Symptoms", styles['Heading2']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("RISK FACTORS:", styles['Heading3']))
    content.append(Paragraph("• Laboratory workers who handle mice, hamsters, or other rodents", styles['Normal']))
    content.append(Paragraph("• People living in areas with high rodent populations", styles['Normal']))
    content.append(Paragraph("• Pet store workers who handle rodents", styles['Normal']))
    content.append(Paragraph("• People with weakened immune systems", styles['Normal']))
    content.append(Paragraph("• Pregnant women (can cause birth defects)", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("SYMPTOMS:", styles['Heading3']))
    content.append(Paragraph("• Fever and chills", styles['Normal']))
    content.append(Paragraph("• Headache", styles['Normal']))
    content.append(Paragraph("• Muscle aches", styles['Normal']))
    content.append(Paragraph("• Nausea and vomiting", styles['Normal']))
    content.append(Paragraph("• Stiff neck", styles['Normal']))
    content.append(Paragraph("• Sensitivity to light", styles['Normal']))
    content.append(Paragraph("• Confusion or drowsiness", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("TREATMENT:", styles['Heading3']))
    content.append(Paragraph("• Supportive care for symptoms", styles['Normal']))
    content.append(Paragraph("• Rest and fluids", styles['Normal']))
    content.append(Paragraph("• Pain relievers for headache and muscle aches", styles['Normal']))
    content.append(Paragraph("• Hospitalization may be required for severe cases", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("PREVENTION:", styles['Heading3']))
    content.append(Paragraph("• Avoid contact with wild rodents", styles['Normal']))
    content.append(Paragraph("• Use proper protective equipment when handling laboratory animals", styles['Normal']))
    content.append(Paragraph("• Keep pet rodents in clean, secure cages", styles['Normal']))
    content.append(Paragraph("• Wash hands thoroughly after handling rodents", styles['Normal']))
    content.append(Spacer(1, 20))
    
    # Diabetes Section
    content.append(Paragraph("DIABETES INFORMATION", styles['Heading2']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("Type 2 Diabetes Risk Factors:", styles['Heading3']))
    content.append(Paragraph("• Family history of diabetes", styles['Normal']))
    content.append(Paragraph("• Being overweight or obese", styles['Normal']))
    content.append(Paragraph("• Physical inactivity", styles['Normal']))
    content.append(Paragraph("• Age (45 or older)", styles['Normal']))
    content.append(Paragraph("• High blood pressure", styles['Normal']))
    content.append(Paragraph("• Abnormal cholesterol levels", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("Diabetes Symptoms:", styles['Heading3']))
    content.append(Paragraph("• Increased thirst", styles['Normal']))
    content.append(Paragraph("• Frequent urination", styles['Normal']))
    content.append(Paragraph("• Extreme fatigue", styles['Normal']))
    content.append(Paragraph("• Blurred vision", styles['Normal']))
    content.append(Paragraph("• Slow-healing sores", styles['Normal']))
    content.append(Paragraph("• Unexplained weight loss", styles['Normal']))
    content.append(Spacer(1, 20))
    
    # Hypertension Section
    content.append(Paragraph("HYPERTENSION (High Blood Pressure)", styles['Heading2']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("Risk Factors:", styles['Heading3']))
    content.append(Paragraph("• Age (risk increases with age)", styles['Normal']))
    content.append(Paragraph("• Family history", styles['Normal']))
    content.append(Paragraph("• Being overweight", styles['Normal']))
    content.append(Paragraph("• Physical inactivity", styles['Normal']))
    content.append(Paragraph("• High sodium diet", styles['Normal']))
    content.append(Paragraph("• Excessive alcohol consumption", styles['Normal']))
    content.append(Paragraph("• Stress", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("Symptoms:", styles['Heading3']))
    content.append(Paragraph("• Headaches", styles['Normal']))
    content.append(Paragraph("• Shortness of breath", styles['Normal']))
    content.append(Paragraph("• Nosebleeds", styles['Normal']))
    content.append(Paragraph("• Dizziness", styles['Normal']))
    content.append(Paragraph("• Chest pain", styles['Normal']))
    content.append(Paragraph("• Visual changes", styles['Normal']))
    content.append(Spacer(1, 20))
    
    # Disclaimer
    content.append(Paragraph("DISCLAIMER:", styles['Heading3']))
    content.append(Paragraph("This document contains general medical information for educational purposes only. Always consult with healthcare professionals for medical advice and treatment.", styles['Normal']))
    
    # Build PDF
    doc.build(content)
    print("✅ PDF created successfully: test_medical_document.pdf")

if __name__ == "__main__":
    create_medical_pdf()

