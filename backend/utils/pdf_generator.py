"""
PDF Report Generator - Creates detailed interview reports with visualizations
"""
from typing import Dict, List
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
import io


class PDFReportGenerator:
    """Generate PDF reports for interview results"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#283593'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Subsection
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#3949ab'),
            spaceAfter=6,
            fontName='Helvetica-Bold'
        ))
    
    def generate_pdf(
        self,
        session_data: Dict,
        output_path: str
    ) -> str:
        """
        Generate comprehensive PDF report
        
        Args:
            session_data: Complete interview session data
            output_path: Path to save PDF
            
        Returns:
            Path to generated PDF
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build document content
        story = []
        
        # 1. Cover Page
        story.extend(self._build_cover_page(session_data))
        story.append(PageBreak())
        
        # 2. Executive Summary
        story.extend(self._build_executive_summary(session_data))
        story.append(Spacer(1, 0.3*inch))
        
        # 3. Score Breakdown
        story.extend(self._build_score_breakdown(session_data))
        story.append(Spacer(1, 0.3*inch))
        
        # 4. Strengths & Weaknesses
        story.extend(self._build_strengths_weaknesses(session_data))
        story.append(PageBreak())
        
        # 5. Question-by-Question Analysis
        story.extend(self._build_question_analysis(session_data))
        story.append(PageBreak())
        
        # 6. Master Learning Path
        story.extend(self._build_learning_path(session_data))
        
        # Build PDF
        doc.build(story)
        return output_path
    
    def _build_cover_page(self, data: Dict) -> List:
        """Build cover page"""
        elements = []
        
        # Title
        elements.append(Spacer(1, 2*inch))
        elements.append(Paragraph("HireReady AI Interview Report", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.5*inch))
        
        # Candidate info
        role = data.get('target_role', 'Unknown')
        level = data.get('experience_level', 'Unknown')
        date = datetime.now().strftime('%B %d, %Y')
        
        info_text = f"""
        <para alignment="center">
        <b>Role:</b> {role.replace('_', ' ').title()}<br/>
        <b>Experience Level:</b> {level.title()}<br/>
        <b>Date:</b> {date}<br/>
        <b>Questions:</b> {len(data.get('questions', []))} 
        </para>
        """
        elements.append(Paragraph(info_text, self.styles['Normal']))
        
        return elements
    
    def _build_executive_summary(self, data: Dict) -> List:
        """Build executive summary section"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        # Calculate overall score
        scores = data.get('scores', [])
        if scores:
            avg_score = sum(scores) / len(scores)
            percentage = (avg_score / 10) * 100
            
            # Overall performance
            if percentage >= 80:
                performance = "Excellent"
                color = colors.green
            elif percentage >= 60:
                performance = "Good"
                color = colors.blue
            elif percentage >= 40:
                performance = "Needs Improvement"
                color = colors.orange
            else:
                performance = "Requires Significant Development"
                color = colors.red
            
            summary_data = [
                ['Metric', 'Score'],
                ['Overall Score', f'{avg_score:.1f}/10'],
                ['Percentage', f'{percentage:.0f}%'],
                ['Performance Level', performance],
                ['Questions Answered', str(len(scores))]
            ]
            
            table = Table(summary_data, colWidths=[3*inch, 2*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 3), (-1, 3), 'Helvetica-Bold'),
                ('TEXTCOLOR', (0, 3), (-1, 3), color)
            ]))
            
            elements.append(table)
        
        return elements
    
    def _build_score_breakdown(self, data: Dict) -> List:
        """Build score breakdown with charts"""
        elements = []
        
        elements.append(Paragraph("Score Breakdown", self.styles['SectionHeader']))
        
        # Create bar chart for question scores
        questions = data.get('questions', [])
        scores = data.get('scores', [])
        
        if questions and scores:
            drawing = Drawing(400, 200)
            chart = VerticalBarChart()
            chart.x = 50
            chart.y = 50
            chart.height = 125
            chart.width = 300
            chart.data = [scores[:min(10, len(scores))]]  # Max 10 bars
            chart.categoryAxis.categoryNames = [f'Q{i+1}' for i in range(len(chart.data[0]))]
            chart.valueAxis.valueMin = 0
            chart.valueAxis.valueMax = 10
            chart.bars[0].fillColor = colors.HexColor('#3949ab')
            
            drawing.add(chart)
            elements.append(drawing)
            elements.append(Spacer(1, 0.2*inch))
        
        # Score components table
        if data.get('score_breakdowns'):
            elements.append(Paragraph("Detailed Scoring Components", self.styles['SubSection']))
            
            breakdown_data = [['Question', 'Accuracy (40%)', 'Depth (30%)', 'Relevance (30%)', 'Total']]
            
            for i, breakdown in enumerate(data.get('score_breakdowns', [])[:10]):
                breakdown_data.append([
                    f'Q{i+1}',
                    f"{breakdown.get('accuracy', 0)}/4",
                    f"{breakdown.get('depth', 0)}/3",
                    f"{breakdown.get('relevance', 0)}/3",
                    f"{breakdown.get('total', 0)}/10"
                ])
            
            table = Table(breakdown_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
        
        return elements
    
    def _build_strengths_weaknesses(self, data: Dict) -> List:
        """Build strengths and weaknesses section"""
        elements = []
        
        elements.append(Paragraph("Strengths & Areas for Improvement", self.styles['SectionHeader']))
        
        # Calculate from scores and topics
        questions = data.get('questions', [])
        scores = data.get('scores', [])
        
        strengths = []
        weaknesses = []
        
        for i, (q, score) in enumerate(zip(questions, scores)):
            topic = q.get('topic', f'Question {i+1}')
            if score >= 7:
                strengths.append((topic, score))
            elif score < 5:
                weaknesses.append((topic, score))
        
        # Strengths
        if strengths:
            elements.append(Paragraph("✓ Strengths (Score ≥ 7/10)", self.styles['SubSection']))
            strength_data = [['Topic', 'Score']]
            for topic, score in strengths[:5]:
                strength_data.append([topic.replace('_', ' ').title(), f'{score}/10'])
            
            table = Table(strength_data, colWidths=[4*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.green),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen)
            ]))
            elements.append(table)
            elements.append(Spacer(1, 0.2*inch))
        
        # Weaknesses
        if weaknesses:
            elements.append(Paragraph("⚠ Areas for Improvement (Score < 5/10)", self.styles['SubSection']))
            weakness_data = [['Topic', 'Score', 'Priority']]
            for topic, score in sorted(weaknesses, key=lambda x: x[1])[:5]:
                priority = "High" if score < 3 else "Medium"
                weakness_data.append([topic.replace('_', ' ').title(), f'{score}/10', priority])
            
            table = Table(weakness_data, colWidths=[3*inch, 1.5*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#d32f2f')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffcdd2'))
            ]))
            elements.append(table)
        
        return elements
    
    def _build_question_analysis(self, data: Dict) -> List:
        """Build question-by-question analysis"""
        elements = []
        
        elements.append(Paragraph("Question-by-Question Analysis", self.styles['SectionHeader']))
        
        questions = data.get('questions', [])
        answers = data.get('answers', [])
        scores = data.get('scores', [])
        feedbacks = data.get('feedbacks', [])
        
        for i, (q, a, score, feedback) in enumerate(zip(questions, answers, scores, feedbacks)):
            elements.append(Paragraph(f"Question {i+1}", self.styles['SubSection']))
            elements.append(Paragraph(f"<b>Q:</b> {q.get('text', '')}", self.styles['Normal']))
            elements.append(Spacer(1, 0.1*inch))
            elements.append(Paragraph(f"<b>Score:</b> {score}/10", self.styles['Normal']))
            elements.append(Paragraph(f"<b>Feedback:</b> {feedback}", self.styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _build_learning_path(self, data: Dict) -> List:
        """Build master learning path"""
        elements = []
        
        elements.append(Paragraph("Master Learning Path", self.styles['SectionHeader']))
        
        # Group resources by topic
        learning_resources = data.get('learning_resources', [])
        
        if learning_resources:
            elements.append(Paragraph(
                "Prioritized learning resources to address identified skill gaps:",
                self.styles['Normal']
            ))
            elements.append(Spacer(1, 0.2*inch))
            
            for i, resource in enumerate(learning_resources[:10], 1):
                topic = resource.get('topic', 'General')
                resources_list = resource.get('resources', [])
                
                elements.append(Paragraph(f"{i}. {topic.replace('_', ' ').title()}", self.styles['SubSection']))
                
                for res in resources_list[:3]:
                    if isinstance(res, dict):
                        title = res.get('title', 'Resource')
                        url = res.get('url', '')
                        elements.append(Paragraph(f"   • <link href='{url}'>{title}</link>", self.styles['Normal']))
                
                elements.append(Spacer(1, 0.1*inch))
        else:
            elements.append(Paragraph("No specific learning resources required. Great job!", self.styles['Normal']))
        
        return elements


def generate_interview_pdf(session_data: Dict, output_path: str) -> str:
    """
    Convenience function to generate PDF report
    
    Args:
        session_data: Interview session data
        output_path: Path to save PDF
        
    Returns:
        Path to generated PDF
    """
    generator = PDFReportGenerator()
    return generator.generate_pdf(session_data, output_path)
