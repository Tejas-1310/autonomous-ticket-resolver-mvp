"""
Progress Analyzer - Analyzes development activity to generate meaningful progress updates
"""

import logging
from typing import Dict, List
from datetime import datetime, timedelta
import re


class ProgressAnalyzer:
    """Analyzes development activity and generates progress insights."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Analysis thresholds
        self.significant_change_threshold = config.get('significant_change_threshold', 3)
        self.progress_keywords = config.get('progress_keywords', [
            'implement', 'add', 'create', 'build', 'develop', 'code',
            'fix', 'resolve', 'solve', 'debug', 'patch',
            'test', 'verify', 'validate', 'check',
            'refactor', 'optimize', 'improve', 'enhance',
            'update', 'modify', 'change', 'edit'
        ])
        
    async def analyze_progress(self, ticket_id: str, activity: Dict) -> Dict:
        """Analyze activity and generate progress insights."""
        try:
            analysis = {
                'ticket_id': ticket_id,
                'timestamp': datetime.now().isoformat(),
                'significant_change': False,
                'progress_score': 0,
                'summary': '',
                'details': {},
                'suggested_status': None
            }
            
            # Analyze file changes
            file_analysis = self._analyze_file_changes(activity.get('file_changes', []))
            analysis['details']['files'] = file_analysis
            
            # Analyze git commits
            commit_analysis = self._analyze_commits(activity.get('git_commits', []))
            analysis['details']['commits'] = commit_analysis
            
            # Calculate overall progress score
            progress_score = self._calculate_progress_score(file_analysis, commit_analysis)
            analysis['progress_score'] = progress_score
            
            # Determine if this is a significant change
            analysis['significant_change'] = progress_score >= self.significant_change_threshold
            
            # Generate summary
            if analysis['significant_change']:
                analysis['summary'] = self._generate_progress_summary(file_analysis, commit_analysis)
                analysis['suggested_status'] = self._suggest_status_transition(file_analysis, commit_analysis)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Failed to analyze progress: {e}")
            return {'error': str(e)}
    
    def _analyze_file_changes(self, file_changes: List[Dict]) -> Dict:
        """Analyze file changes for patterns and significance."""
        try:
            analysis = {
                'total_changes': len(file_changes),
                'files_modified': len(set(change['file_path'] for change in file_changes)),
                'change_types': {},
                'file_types': {},
                'activity_pattern': 'unknown'
            }
            
            # Count change types
            for change in file_changes:
                change_type = change.get('change_type', 'unknown')
                analysis['change_types'][change_type] = analysis['change_types'].get(change_type, 0) + 1
                
                # Count file types
                file_ext = change['file_path'].split('.')[-1] if '.' in change['file_path'] else 'no_ext'
                analysis['file_types'][file_ext] = analysis['file_types'].get(file_ext, 0) + 1
            
            # Determine activity pattern
            if analysis['total_changes'] > 10:
                analysis['activity_pattern'] = 'heavy_development'
            elif analysis['total_changes'] > 5:
                analysis['activity_pattern'] = 'moderate_development'
            elif analysis['total_changes'] > 0:
                analysis['activity_pattern'] = 'light_development'
            else:
                analysis['activity_pattern'] = 'no_activity'
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Failed to analyze file changes: {e}")
            return {}
    
    def _analyze_commits(self, commits: List[Dict]) -> Dict:
        """Analyze git commits for progress indicators."""
        try:
            analysis = {
                'commit_count': len(commits),
                'total_files_changed': sum(commit.get('files_changed', 0) for commit in commits),
                'commit_types': {},
                'progress_indicators': []
            }
            
            for commit in commits:
                message = commit.get('message', '').lower()
                
                # Categorize commit type
                commit_type = self._categorize_commit(message)
                analysis['commit_types'][commit_type] = analysis['commit_types'].get(commit_type, 0) + 1
                
                # Extract progress indicators
                indicators = self._extract_progress_indicators(message)
                analysis['progress_indicators'].extend(indicators)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Failed to analyze commits: {e}")
            return {}
    
    def _categorize_commit(self, commit_message: str) -> str:
        """Categorize commit based on message content."""
        message_lower = commit_message.lower()
        
        if any(keyword in message_lower for keyword in ['fix', 'bug', 'resolve', 'patch']):
            return 'bugfix'
        elif any(keyword in message_lower for keyword in ['feat', 'feature', 'add', 'implement']):
            return 'feature'
        elif any(keyword in message_lower for keyword in ['test', 'spec', 'coverage']):
            return 'testing'
        elif any(keyword in message_lower for keyword in ['refactor', 'clean', 'optimize']):
            return 'refactoring'
        elif any(keyword in message_lower for keyword in ['doc', 'readme', 'comment']):
            return 'documentation'
        else:
            return 'other'
    
    def _extract_progress_indicators(self, commit_message: str) -> List[str]:
        """Extract progress indicators from commit message."""
        indicators = []
        message_lower = commit_message.lower()
        
        for keyword in self.progress_keywords:
            if keyword in message_lower:
                indicators.append(keyword)
        
        return indicators
    
    def _calculate_progress_score(self, file_analysis: Dict, commit_analysis: Dict) -> float:
        """Calculate overall progress score based on activity."""
        try:
            score = 0
            
            # File change scoring
            files_modified = file_analysis.get('files_modified', 0)
            total_changes = file_analysis.get('total_changes', 0)
            
            score += min(files_modified * 0.5, 3)  # Up to 3 points for file diversity
            score += min(total_changes * 0.1, 2)   # Up to 2 points for change volume
            
            # Commit scoring
            commit_count = commit_analysis.get('commit_count', 0)
            files_in_commits = commit_analysis.get('total_files_changed', 0)
            progress_indicators = len(commit_analysis.get('progress_indicators', []))
            
            score += min(commit_count * 1, 3)      # Up to 3 points for commits
            score += min(files_in_commits * 0.2, 2) # Up to 2 points for commit scope
            score += min(progress_indicators * 0.3, 2) # Up to 2 points for meaningful commits
            
            # Activity pattern bonus
            pattern = file_analysis.get('activity_pattern', 'unknown')
            if pattern == 'heavy_development':
                score += 1
            elif pattern == 'moderate_development':
                score += 0.5
            
            return round(score, 2)
            
        except Exception as e:
            self.logger.error(f"Failed to calculate progress score: {e}")
            return 0
    
    def _generate_progress_summary(self, file_analysis: Dict, commit_analysis: Dict) -> str:
        """Generate human-readable progress summary."""
        try:
            parts = []
            
            # File activity summary
            files_modified = file_analysis.get('files_modified', 0)
            total_changes = file_analysis.get('total_changes', 0)
            
            if files_modified > 0:
                if files_modified == 1:
                    parts.append(f"Modified 1 file")
                else:
                    parts.append(f"Modified {files_modified} files")
                
                if total_changes > files_modified:
                    parts.append(f"with {total_changes} total changes")
            
            # Commit summary
            commits = commit_analysis.get('commit_count', 0)
            if commits > 0:
                commit_types = commit_analysis.get('commit_types', {})
                main_type = max(commit_types.keys(), key=lambda k: commit_types[k]) if commit_types else 'development'
                
                if commits == 1:
                    parts.append(f"Made 1 commit ({main_type})")
                else:
                    parts.append(f"Made {commits} commits (primarily {main_type})")
            
            # Activity pattern
            pattern = file_analysis.get('activity_pattern', 'unknown')
            if pattern == 'heavy_development':
                parts.append("Intensive development session")
            elif pattern == 'moderate_development':
                parts.append("Steady progress")
            
            # Combine parts
            if parts:
                summary = "Making progress on implementation. " + ". ".join(parts) + "."
            else:
                summary = "Continued work on ticket."
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Failed to generate summary: {e}")
            return "Progress update available."
    
    def _suggest_status_transition(self, file_analysis: Dict, commit_analysis: Dict) -> str:
        """Suggest status transition based on activity patterns."""
        try:
            commit_types = commit_analysis.get('commit_types', {})
            progress_score = self._calculate_progress_score(file_analysis, commit_analysis)
            
            # High activity with testing commits suggests ready for review
            if commit_types.get('testing', 0) > 0 and progress_score > 5:
                return "Code Review"
            
            # Feature commits with documentation suggests completion
            if (commit_types.get('feature', 0) > 0 and 
                commit_types.get('documentation', 0) > 0 and 
                progress_score > 6):
                return "Code Review"
            
            # Heavy development activity suggests work in progress
            if progress_score > 4:
                return "In Progress"
            
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to suggest status transition: {e}")
            return None
