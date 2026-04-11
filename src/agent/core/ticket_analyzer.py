#!/usr/bin/env python3
"""
Ticket Analyzer - Intelligent ticket description parsing and analysis
"""

import logging
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

class TicketType(Enum):
    """Ticket type classification."""
    FEATURE = "feature"
    BUG = "bug"
    TASK = "task"
    IMPROVEMENT = "improvement"
    RESEARCH = "research"

class Priority(Enum):
    """Priority levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class TicketAnalysis:
    """Ticket analysis results."""
    ticket_type: TicketType
    priority: Priority
    components: List[str]
    technologies: List[str]
    requirements: List[str]
    acceptance_criteria: List[str]
    estimated_complexity: str
    related_files: List[str]
    suggested_approach: str

class TicketAnalyzer:
    """Intelligent ticket description analyzer."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Technology patterns
        self.tech_patterns = {
            'python': r'\b(?:python|\.py|django|flask|fastapi)\b',
            'javascript': r'\b(?:javascript|js|node|react|vue|angular)\b',
            'java': r'\b(?:java|spring|maven|gradle)\b',
            'database': r'\b(?:sql|mysql|postgres|mongodb|database|db)\b',
            'api': r'\b(?:api|rest|graphql|endpoint|service)\b',
            'frontend': r'\b(?:ui|frontend|html|css|component|interface)\b',
            'backend': r'\b(?:backend|server|service|microservice)\b',
            'testing': r'\b(?:test|testing|unit|integration|e2e)\b',
            'security': r'\b(?:security|auth|authentication|authorization|encryption)\b',
            'performance': r'\b(?:performance|optimization|speed|memory|cache)\b'
        }
        
        # Component patterns
        self.component_patterns = {
            'user_management': r'\b(?:user|account|profile|registration|login)\b',
            'authentication': r'\b(?:auth|login|password|token|session)\b',
            'payment': r'\b(?:payment|billing|subscription|checkout)\b',
            'notification': r'\b(?:notification|email|sms|alert)\b',
            'reporting': r'\b(?:report|analytics|dashboard|metrics)\b',
            'search': r'\b(?:search|filter|query|index)\b',
            'file_management': r'\b(?:file|upload|download|storage|document)\b',
            'integration': r'\b(?:integration|webhook|api|third.party)\b'
        }
        
        # Priority indicators
        self.priority_indicators = {
            Priority.CRITICAL: r'\b(?:critical|urgent|blocker|production.down|security.breach)\b',
            Priority.HIGH: r'\b(?:high|important|asap|deadline|customer.impact)\b',
            Priority.MEDIUM: r'\b(?:medium|normal|standard|enhancement)\b',
            Priority.LOW: r'\b(?:low|nice.to.have|future|minor)\b'
        }
        
        # Type indicators
        self.type_indicators = {
            TicketType.BUG: r'\b(?:bug|error|issue|broken|fix|defect|crash)\b',
            TicketType.FEATURE: r'\b(?:feature|new|add|implement|create|build)\b',
            TicketType.IMPROVEMENT: r'\b(?:improve|enhance|optimize|refactor|upgrade)\b',
            TicketType.TASK: r'\b(?:task|chore|maintenance|cleanup|update)\b',
            TicketType.RESEARCH: r'\b(?:research|investigate|analyze|study|explore)\b'
        }
    
    async def analyze_ticket(self, ticket_data: Dict[str, Any]) -> TicketAnalysis:
        """Analyze ticket description and extract meaningful information."""
        
        description = ticket_data.get('desc', '') or ticket_data.get('description', '')
        title = ticket_data.get('name', '') or ticket_data.get('title', '')
        
        # Combine title and description for analysis
        full_text = f"{title} {description}".lower()
        
        self.logger.info(f"Analyzing ticket: {title}")
        
        # Classify ticket type
        ticket_type = self._classify_type(full_text)
        
        # Determine priority
        priority = self._determine_priority(full_text)
        
        # Extract components
        components = self._extract_components(full_text)
        
        # Extract technologies
        technologies = self._extract_technologies(full_text)
        
        # Extract requirements
        requirements = self._extract_requirements(description)
        
        # Extract acceptance criteria
        acceptance_criteria = self._extract_acceptance_criteria(description)
        
        # Estimate complexity
        complexity = self._estimate_complexity(full_text, requirements, acceptance_criteria)
        
        # Suggest related files
        related_files = self._suggest_related_files(components, technologies)
        
        # Suggest approach
        approach = self._suggest_approach(ticket_type, components, technologies)
        
        analysis = TicketAnalysis(
            ticket_type=ticket_type,
            priority=priority,
            components=components,
            technologies=technologies,
            requirements=requirements,
            acceptance_criteria=acceptance_criteria,
            estimated_complexity=complexity,
            related_files=related_files,
            suggested_approach=approach
        )
        
        self.logger.info(f"Ticket analysis complete: {ticket_type.value}, {priority.value}")
        return analysis
    
    def _classify_type(self, text: str) -> TicketType:
        """Classify ticket type based on content."""
        scores = {}
        for ticket_type, pattern in self.type_indicators.items():
            matches = len(re.findall(pattern, text, re.IGNORECASE))
            scores[ticket_type] = matches
        
        return max(scores, key=scores.get) if any(scores.values()) else TicketType.TASK
    
    def _determine_priority(self, text: str) -> Priority:
        """Determine priority based on content."""
        for priority, pattern in self.priority_indicators.items():
            if re.search(pattern, text, re.IGNORECASE):
                return priority
        return Priority.MEDIUM
    
    def _extract_components(self, text: str) -> List[str]:
        """Extract relevant components from text."""
        components = []
        for component, pattern in self.component_patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                components.append(component)
        return components
    
    def _extract_technologies(self, text: str) -> List[str]:
        """Extract technologies mentioned in text."""
        technologies = []
        for tech, pattern in self.tech_patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                technologies.append(tech)
        return technologies
    
    def _extract_requirements(self, description: str) -> List[str]:
        """Extract requirements from description."""
        requirements = []
        
        # Look for numbered lists, bullet points, or "should" statements
        patterns = [
            r'^\d+\.\s*(.+)$',  # Numbered lists
            r'^[-*]\s*(.+)$',   # Bullet points
            r'(?:should|must|shall|will)\s+(.+?)(?:\.|$)',  # Requirements language
            r'(?:requirement|req):\s*(.+?)(?:\.|$)'  # Explicit requirements
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description, re.MULTILINE | re.IGNORECASE)
            requirements.extend([match.strip() for match in matches if match.strip()])
        
        return list(set(requirements))  # Remove duplicates
    
    def _extract_acceptance_criteria(self, description: str) -> List[str]:
        """Extract acceptance criteria from description."""
        criteria = []
        
        # Look for acceptance criteria patterns
        patterns = [
            r'(?:acceptance criteria|ac):\s*(.+?)(?:\n\n|\Z)',
            r'(?:given|when|then)\s+(.+?)(?:\n|$)',
            r'(?:verify|ensure|check)\s+(.+?)(?:\n|$)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description, re.MULTILINE | re.IGNORECASE | re.DOTALL)
            for match in matches:
                # Split on newlines and clean up
                lines = [line.strip() for line in match.split('\n') if line.strip()]
                criteria.extend(lines)
        
        return list(set(criteria))
    
    def _estimate_complexity(self, text: str, requirements: List[str], criteria: List[str]) -> str:
        """Estimate implementation complexity."""
        complexity_score = 0
        
        # Base complexity from text analysis
        if len(text.split()) > 100:
            complexity_score += 2
        elif len(text.split()) > 50:
            complexity_score += 1
        
        # Requirements complexity
        complexity_score += len(requirements) * 0.5
        complexity_score += len(criteria) * 0.3
        
        # Technology complexity
        complex_patterns = r'\b(?:integration|migration|refactor|architecture|performance|security|scalability)\b'
        complexity_score += len(re.findall(complex_patterns, text, re.IGNORECASE)) * 2
        
        if complexity_score >= 8:
            return "High"
        elif complexity_score >= 4:
            return "Medium"
        else:
            return "Low"
    
    def _suggest_related_files(self, components: List[str], technologies: List[str]) -> List[str]:
        """Suggest files that might be related to this ticket."""
        suggested_files = []
        
        # Map components to likely file patterns
        component_files = {
            'user_management': ['user', 'account', 'profile'],
            'authentication': ['auth', 'login', 'session'],
            'payment': ['payment', 'billing', 'checkout'],
            'notification': ['notification', 'email', 'alert'],
            'reporting': ['report', 'analytics', 'dashboard'],
            'search': ['search', 'filter', 'query'],
            'file_management': ['file', 'upload', 'storage'],
            'integration': ['integration', 'webhook', 'api']
        }
        
        for component in components:
            if component in component_files:
                for pattern in component_files[component]:
                    suggested_files.extend([
                        f"src/**/*{pattern}*.py",
                        f"src/**/*{pattern}*.js",
                        f"src/**/*{pattern}*.java",
                        f"config/*{pattern}*",
                        f"tests/**/*{pattern}*"
                    ])
        
        return list(set(suggested_files))
    
    def _suggest_approach(self, ticket_type: TicketType, components: List[str], technologies: List[str]) -> str:
        """Suggest implementation approach."""
        approaches = {
            TicketType.FEATURE: "1. Analyze requirements\n2. Design solution architecture\n3. Implement core functionality\n4. Add tests\n5. Update documentation",
            TicketType.BUG: "1. Reproduce the issue\n2. Identify root cause\n3. Implement fix\n4. Add regression tests\n5. Verify fix",
            TicketType.IMPROVEMENT: "1. Analyze current implementation\n2. Identify improvement opportunities\n3. Refactor/optimize code\n4. Update tests\n5. Measure improvements",
            TicketType.TASK: "1. Break down task into subtasks\n2. Execute each subtask\n3. Verify completion\n4. Update documentation",
            TicketType.RESEARCH: "1. Define research questions\n2. Gather information\n3. Analyze findings\n4. Document conclusions\n5. Provide recommendations"
        }
        
        base_approach = approaches.get(ticket_type, approaches[TicketType.TASK])
        
        # Add technology-specific considerations
        if 'database' in technologies:
            base_approach += "\n\nDatabase considerations:\n- Review schema changes\n- Plan migrations\n- Consider performance impact"
        
        if 'api' in technologies:
            base_approach += "\n\nAPI considerations:\n- Design endpoints\n- Define request/response formats\n- Add API documentation"
        
        if 'security' in technologies:
            base_approach += "\n\nSecurity considerations:\n- Review security implications\n- Add security tests\n- Update security documentation"
        
        return base_approach
