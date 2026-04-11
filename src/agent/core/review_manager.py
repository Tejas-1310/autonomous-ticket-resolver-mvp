#!/usr/bin/env python3
"""
Review Manager - Automated code review and progress assessment
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

class ReviewManager:
    """Manages automated reviews and developer feedback."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Review criteria
        self.review_criteria = {
            'code_quality': {
                'weight': 0.3,
                'checks': ['complexity', 'style', 'documentation']
            },
            'progress': {
                'weight': 0.25,
                'checks': ['velocity', 'milestone_completion', 'time_tracking']
            },
            'testing': {
                'weight': 0.2,
                'checks': ['test_coverage', 'test_quality', 'edge_cases']
            },
            'requirements': {
                'weight': 0.15,
                'checks': ['requirement_coverage', 'acceptance_criteria']
            },
            'integration': {
                'weight': 0.1,
                'checks': ['api_compatibility', 'dependency_management']
            }
        }
    
    async def generate_review_report(self, ticket_id: str, progress: Dict[str, Any], 
                                   ticket_analysis: Any, activity: Dict[str, Any]) -> str:
        """Generate comprehensive review report."""
        
        self.logger.info(f"Generating review report for {ticket_id}")
        
        # Calculate review scores
        scores = await self._calculate_review_scores(progress, ticket_analysis, activity)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(scores, progress, activity)
        
        # Assess risks
        risks = await self._assess_risks(progress, activity, ticket_analysis)
        
        # Create review report
        report = self._format_review_report(ticket_id, scores, recommendations, risks, progress)
        
        return report
    
    async def _calculate_review_scores(self, progress: Dict[str, Any], 
                                     ticket_analysis: Any, activity: Dict[str, Any]) -> Dict[str, float]:
        """Calculate scores for different review criteria."""
        
        scores = {}
        
        # Code Quality Score
        code_quality = 0.0
        if activity.get('files_changed', 0) > 0:
            # Simple heuristics - in production, integrate with static analysis tools
            complexity_score = min(1.0, 1.0 - (activity.get('lines_added', 0) / 1000))  # Penalize very large changes
            style_score = 0.8  # Assume decent style (integrate with linter)
            doc_score = 0.7 if activity.get('comments_added', 0) > 0 else 0.5
            code_quality = (complexity_score + style_score + doc_score) / 3
        scores['code_quality'] = code_quality
        
        # Progress Score
        progress_score = 0.0
        if progress.get('completion_percentage', 0) > 0:
            velocity = progress.get('completion_percentage', 0) / 100
            milestone_score = 1.0 if progress.get('milestones_completed', 0) > 0 else 0.5
            time_score = 1.0 if progress.get('time_on_track', True) else 0.3
            progress_score = (velocity + milestone_score + time_score) / 3
        scores['progress'] = progress_score
        
        # Testing Score
        testing_score = 0.0
        test_files = activity.get('test_files_changed', 0)
        total_files = activity.get('files_changed', 1)
        if total_files > 0:
            coverage_score = min(1.0, test_files / total_files)
            quality_score = 0.8  # Assume good test quality
            edge_case_score = 0.7  # Assume some edge case coverage
            testing_score = (coverage_score + quality_score + edge_case_score) / 3
        scores['testing'] = testing_score
        
        # Requirements Score
        requirements_score = 0.8  # Assume requirements are being followed
        if hasattr(ticket_analysis, 'requirements') and ticket_analysis.requirements:
            req_coverage = min(1.0, progress.get('requirements_addressed', 0) / len(ticket_analysis.requirements))
            ac_coverage = 0.7  # Assume decent acceptance criteria coverage
            requirements_score = (req_coverage + ac_coverage) / 2
        scores['requirements'] = requirements_score
        
        # Integration Score
        integration_score = 0.8  # Assume good integration practices
        if activity.get('api_changes', 0) > 0:
            api_score = 0.7  # Assume API compatibility maintained
            dep_score = 0.8   # Assume dependencies managed well
            integration_score = (api_score + dep_score) / 2
        scores['integration'] = integration_score
        
        return scores
    
    async def _generate_recommendations(self, scores: Dict[str, float], 
                                      progress: Dict[str, Any], activity: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations."""
        
        recommendations = []
        
        # Code quality recommendations
        if scores['code_quality'] < 0.7:
            recommendations.append("🔧 Consider refactoring complex code sections")
            recommendations.append("📝 Add more inline documentation and comments")
        
        # Progress recommendations
        if scores['progress'] < 0.6:
            recommendations.append("⏰ Review timeline - consider breaking down tasks further")
            recommendations.append("🎯 Focus on completing current milestone before adding new features")
        
        # Testing recommendations
        if scores['testing'] < 0.6:
            recommendations.append("🧪 Increase test coverage - add unit tests for new functionality")
            recommendations.append("🔍 Add integration tests for critical paths")
        
        # Requirements recommendations
        if scores['requirements'] < 0.7:
            recommendations.append("📋 Review requirements - ensure all acceptance criteria are addressed")
            recommendations.append("✅ Update ticket with progress on specific requirements")
        
        # Integration recommendations
        if scores['integration'] < 0.7:
            recommendations.append("🔗 Review API changes for backward compatibility")
            recommendations.append("📦 Update dependency documentation")
        
        # Activity-based recommendations
        if activity.get('commits', 0) == 0:
            recommendations.append("💾 Consider making incremental commits to track progress")
        
        if activity.get('files_changed', 0) > 10:
            recommendations.append("📁 Large changeset detected - consider splitting into smaller commits")
        
        return recommendations
    
    async def _assess_risks(self, progress: Dict[str, Any], activity: Dict[str, Any], 
                          ticket_analysis: Any) -> List[Dict[str, Any]]:
        """Assess potential risks in the current implementation."""
        
        risks = []
        
        # Timeline risks
        if progress.get('completion_percentage', 0) < 50 and progress.get('time_elapsed_percentage', 0) > 70:
            risks.append({
                'type': 'timeline',
                'severity': 'high',
                'description': 'Behind schedule - completion rate lower than time elapsed',
                'mitigation': 'Consider scope reduction or timeline extension'
            })
        
        # Complexity risks
        if activity.get('lines_added', 0) > 500:
            risks.append({
                'type': 'complexity',
                'severity': 'medium',
                'description': 'Large code changes detected',
                'mitigation': 'Ensure adequate testing and code review'
            })
        
        # Quality risks
        if activity.get('test_files_changed', 0) == 0 and activity.get('files_changed', 0) > 0:
            risks.append({
                'type': 'quality',
                'severity': 'medium',
                'description': 'No test files modified despite code changes',
                'mitigation': 'Add appropriate test coverage'
            })
        
        # Integration risks
        if hasattr(ticket_analysis, 'technologies') and 'database' in ticket_analysis.technologies:
            if activity.get('schema_changes', 0) > 0:
                risks.append({
                    'type': 'integration',
                    'severity': 'high',
                    'description': 'Database schema changes detected',
                    'mitigation': 'Plan migration strategy and backup procedures'
                })
        
        # Dependency risks
        if activity.get('dependency_changes', 0) > 0:
            risks.append({
                'type': 'dependency',
                'severity': 'medium',
                'description': 'Dependency changes detected',
                'mitigation': 'Verify compatibility and update documentation'
            })
        
        return risks
    
    def _format_review_report(self, ticket_id: str, scores: Dict[str, float], 
                            recommendations: List[str], risks: List[Dict[str, Any]], 
                            progress: Dict[str, Any]) -> str:
        """Format the review report."""
        
        # Calculate overall score
        overall_score = sum(
            scores[criterion] * self.review_criteria[criterion]['weight']
            for criterion in scores
        )
        
        # Determine status
        if overall_score >= 0.8:
            status = "🟢 Excellent"
            status_icon = "✅"
        elif overall_score >= 0.6:
            status = "🟡 Good"
            status_icon = "👍"
        else:
            status = "🔴 Needs Attention"
            status_icon = "⚠️"
        
        # Format report
        report = f"""🔍 **Automated Review Report** - {datetime.now().strftime('%Y-%m-%d %H:%M')}

{status_icon} **Overall Status**: {status} ({overall_score:.1%})

## 📊 Quality Metrics
"""
        
        # Add individual scores
        for criterion, score in scores.items():
            criterion_name = criterion.replace('_', ' ').title()
            score_bar = "█" * int(score * 10) + "░" * (10 - int(score * 10))
            report += f"**{criterion_name}**: {score:.1%} `{score_bar}`\n"
        
        # Add progress summary
        report += f"""
## 📈 Progress Summary
- **Completion**: {progress.get('completion_percentage', 0):.1f}%
- **Files Modified**: {progress.get('files_changed', 0)}
- **Commits Made**: {progress.get('commits', 0)}
- **Time Elapsed**: {progress.get('time_elapsed_percentage', 0):.1f}%
"""
        
        # Add recommendations
        if recommendations:
            report += "\n## 💡 Recommendations\n"
            for rec in recommendations[:5]:  # Limit to top 5
                report += f"• {rec}\n"
        
        # Add risks
        if risks:
            report += "\n## ⚠️ Risk Assessment\n"
            for risk in risks[:3]:  # Limit to top 3
                severity_icon = "🔴" if risk['severity'] == 'high' else "🟡" if risk['severity'] == 'medium' else "🟢"
                report += f"{severity_icon} **{risk['type'].title()}**: {risk['description']}\n"
                report += f"   *Mitigation*: {risk['mitigation']}\n\n"
        
        # Add next steps
        report += """## 🎯 Next Steps
"""
        if overall_score >= 0.8:
            report += "• Continue current approach - excellent progress!\n"
            report += "• Consider preparing for code review phase\n"
        elif overall_score >= 0.6:
            report += "• Address top recommendations to improve quality\n"
            report += "• Continue with current implementation approach\n"
        else:
            report += "• Review and address identified risks immediately\n"
            report += "• Consider pausing for manual review and planning\n"
        
        report += f"\n*Next automated review in {30} minutes*"
        
        return report
