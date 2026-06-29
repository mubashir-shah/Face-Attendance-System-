"""
Export Utilities (CSV & PDF)
Face Attendance System
"""
import csv
import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer


def export_attendance_csv(records):
    """
    Export attendance records to CSV format.
    Returns a StringIO object with CSV data.
    """
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header row
    writer.writerow([
        'ID', 'Full Name', 'User Code', 'Department',
        'Date', 'Time In', 'Time Out', 'Status', 'Confidence Score'
    ])
    
    # Data rows
    for record in records:
        writer.writerow([
            record.id,
            record.user.full_name if record.user else 'N/A',
            record.user.user_code if record.user else 'N/A',
            record.user.department if record.user else 'N/A',
            record.date.strftime('%Y-%m-%d') if record.date else '',
            record.time_in.strftime('%H:%M:%S') if record.time_in else '',
            record.time_out.strftime('%H:%M:%S') if record.time_out else '',
            record.status,
            f"{record.confidence_score:.2f}" if record.confidence_score else ''
        ])
    
    output.seek(0)
    return output


def export_attendance_pdf(records, title="Attendance Report"):
    """
    Export attendance records to PDF format.
    Returns a BytesIO object with PDF data.
    """
    output = io.BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=20,
        textColor=colors.HexColor('#1a1a2e')
    )
    elements.append(Paragraph(title, title_style))
    
    # Subtitle with generation date
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=20,
        textColor=colors.grey
    )
    elements.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        subtitle_style
    ))
    elements.append(Spacer(1, 12))
    
    # Table data
    header = ['#', 'Full Name', 'User Code', 'Department', 'Date', 'Time In', 'Time Out', 'Status', 'Confidence']
    data = [header]
    
    for i, record in enumerate(records, 1):
        data.append([
            str(i),
            record.user.full_name if record.user else 'N/A',
            record.user.user_code if record.user else 'N/A',
            record.user.department if record.user else 'N/A',
            record.date.strftime('%Y-%m-%d') if record.date else '',
            record.time_in.strftime('%H:%M:%S') if record.time_in else '',
            record.time_out.strftime('%H:%M:%S') if record.time_out else '',
            record.status.title(),
            f"{record.confidence_score:.1%}" if record.confidence_score else ''
        ])
    
    if len(data) == 1:
        data.append(['', '', '', '', 'No records found', '', '', '', ''])
    
    # Create table
    col_widths = [30, 110, 80, 80, 80, 70, 70, 60, 70]
    table = Table(data, colWidths=col_widths)
    
    # Table style
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4361ee')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
    ]))
    
    elements.append(table)
    
    # Summary
    elements.append(Spacer(1, 20))
    summary_style = ParagraphStyle(
        'Summary',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#495057')
    )
    total = len(records)
    present = sum(1 for r in records if r.status == 'present')
    elements.append(Paragraph(
        f"Total Records: {total} | Present: {present} | Absent: {total - present}",
        summary_style
    ))
    
    doc.build(elements)
    output.seek(0)
    return output
