# components/export_handler.py
"""
PDF export functionality for chat history and reports.
"""

import io
import json
from datetime import datetime
from typing import List, Dict
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import streamlit as st

class PDFExporter:
    """
    Exports chat history and reports to PDF format.
    """
    
    def __init__(self):
        """Initialize PDF exporter."""
        self.styles = getSampleStyleSheet()
        self._add_custom_styles()
    
    def _add_custom_styles(self):
        """Add custom styles for PDF."""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2E7D32'),
            alignment=TA_CENTER,
            spaceAfter=30
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1B5E20'),
            spaceAfter=10
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=14,
            spaceAfter=6
        ))
        
        self.styles.add(ParagraphStyle(
            name='UserMessage',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#1565C0'),
            leftIndent=20,
            spaceAfter=4
        ))
        
        self.styles.add(ParagraphStyle(
            name='AssistantMessage',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#2E7D32'),
            leftIndent=20,
            spaceAfter=4
        ))
    
    def export_chat_history(self, chat_history: List[Dict], username: str) -> bytes:
        """
        Export chat history to PDF.
        
        Args:
            chat_history: List of chat messages
            username: User's username
            
        Returns:
            PDF bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Build content
        story = []
        
        # Title
        story.append(Paragraph(
            f"Emotional Therapy Session Report",
            self.styles['CustomTitle']
        ))
        
        # User info
        story.append(Paragraph(
            f"User: {username}",
            self.styles['CustomHeading']
        ))
        story.append(Paragraph(
            f"Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
            self.styles['CustomBody']
        ))
        story.append(Spacer(1, 0.2 * inch))
        
        # Stats summary
        story.append(Paragraph(
            "Session Summary",
            self.styles['CustomHeading']
        ))
        
        # Count messages
        user_msgs = [m for m in chat_history if m.get('role') == 'user']
        assistant_msgs = [m for m in chat_history if m.get('role') == 'assistant']
        
        stats_data = [
            ["Metric", "Value"],
            ["Total Messages", str(len(chat_history))],
            ["User Messages", str(len(user_msgs))],
            ["Assistant Messages", str(len(assistant_msgs))],
            ["Emotions Detected", str(len(set(
                m.get('details', {}).get('emotion_analysis', {}).get('emotions_detected', [])
                for m in chat_history if 'details' in m
            )))]
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8F5E9')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1B5E20')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 0.3 * inch))
        
        # Chat history
        story.append(Paragraph(
            "Conversation History",
            self.styles['CustomHeading']
        ))
        
        for msg in chat_history:
            if msg.get('role') == 'user':
                story.append(Paragraph(
                    f"<b>You:</b> {msg['content']}",
                    self.styles['UserMessage']
                ))
            else:
                story.append(Paragraph(
                    f"<b>Assistant:</b> {msg['content']}",
                    self.styles['AssistantMessage']
                ))
            
            # Add emotion details if available
            if 'details' in msg and msg['details'].get('emotion_analysis'):
                emotion = msg['details']['emotion_analysis']
                if emotion.get('emotions_detected'):
                    story.append(Paragraph(
                        f"<i>Emotion: {emotion['emotions_detected'][0]}, "
                        f"Intensity: {emotion.get('intensity', 5)}/10</i>",
                        self.styles['CustomBody']
                    ))
            
            story.append(Spacer(1, 0.1 * inch))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    def export_emotion_report(self, emotion_history: pd.DataFrame, username: str) -> bytes:
        """
        Export emotion analysis report to PDF.
        
        Args:
            emotion_history: DataFrame with emotion data
            username: User's username
            
        Returns:
            PDF bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Title
        story.append(Paragraph(
            "Emotion Analysis Report",
            self.styles['CustomTitle']
        ))
        
        story.append(Paragraph(
            f"User: {username}",
            self.styles['CustomHeading']
        ))
        story.append(Paragraph(
            f"Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
            self.styles['CustomBody']
        ))
        story.append(Spacer(1, 0.2 * inch))
        
        if not emotion_history.empty:
            # Emotion distribution
            story.append(Paragraph(
                "Emotion Distribution",
                self.styles['CustomHeading']
            ))
            
            emotion_counts = emotion_history['emotion'].value_counts()
            
            # Create emotion table
            table_data = [["Emotion", "Count", "Percentage"]]
            for emotion, count in emotion_counts.items():
                percentage = (count / len(emotion_history)) * 100
                table_data.append([
                    emotion.capitalize(),
                    str(count),
                    f"{percentage:.1f}%"
                ])
            
            if len(table_data) > 1:
                emotion_table = Table(table_data, colWidths=[2*inch, 2*inch, 2*inch])
                emotion_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8F5E9')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1B5E20')),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                story.append(emotion_table)
                story.append(Spacer(1, 0.3 * inch))
            
            # Emotion timeline summary
            story.append(Paragraph(
                "Emotion Timeline Summary",
                self.styles['CustomHeading']
            ))
            
            story.append(Paragraph(
                f"Total entries: {len(emotion_history)}",
                self.styles['CustomBody']
            ))
            story.append(Paragraph(
                f"Date range: {emotion_history['timestamp'].min().strftime('%Y-%m-%d')} to "
                f"{emotion_history['timestamp'].max().strftime('%Y-%m-%d')}",
                self.styles['CustomBody']
            ))
            
            # Average intensity by emotion
            avg_intensity = emotion_history.groupby('emotion')['intensity'].mean()
            
            story.append(Spacer(1, 0.2 * inch))
            story.append(Paragraph(
                "Average Intensity by Emotion",
                self.styles['CustomHeading']
            ))
            
            intensity_data = [["Emotion", "Average Intensity"]]
            for emotion, intensity in avg_intensity.items():
                intensity_data.append([
                    emotion.capitalize(),
                    f"{intensity:.1f}/10"
                ])
            
            if len(intensity_data) > 1:
                intensity_table = Table(intensity_data, colWidths=[3*inch, 3*inch])
                intensity_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8F5E9')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1B5E20')),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                story.append(intensity_table)
        else:
            story.append(Paragraph(
                "No emotion data available for this period.",
                self.styles['CustomBody']
            ))
        
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()