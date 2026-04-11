#!/usr/bin/env python3
"""
Codebase Scanner - Intelligent code analysis and pattern detection
"""

import os
import ast
import logging
import fnmatch
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass

@dataclass
class CodeFile:
    """Represents a code file with metadata."""
    path: str
    language: str
    size: int
    functions: List[str]
    classes: List[str]
    imports: List[str]
    complexity_score: int
    last_modified: float

@dataclass
class CodebaseAnalysis:
    """Results of codebase analysis."""
    total_files: int
    languages: Dict[str, int]
    relevant_files: List[CodeFile]
    suggested_patterns: List[str]
    reusable_components: List[str]
    architecture_insights: Dict[str, Any]

class CodebaseScanner:
    """Intelligent codebase scanner and analyzer."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.logger = logging.getLogger(__name__)
        
        # File patterns to scan
        self.code_patterns = {
            'python': ['*.py'],
            'javascript': ['*.js', '*.ts', '*.jsx', '*.tsx'],
            'java': ['*.java'],
            'csharp': ['*.cs'],
            'cpp': ['*.cpp', '*.cc', '*.cxx', '*.h', '*.hpp'],
            'go': ['*.go'],
            'rust': ['*.rs'],
            'php': ['*.php'],
            'ruby': ['*.rb'],
            'yaml': ['*.yml', '*.yaml'],
            'json': ['*.json'],
            'sql': ['*.sql'],
            'html': ['*.html', '*.htm'],
            'css': ['*.css', '*.scss', '*.sass']
        }
        
        # Directories to ignore
        self.ignore_patterns = [
            '__pycache__', '.git', '.svn', 'node_modules', '.vscode', '.idea',
            'build', 'dist', 'target', 'bin', 'obj', '.pytest_cache',
            'venv', 'env', '.env', 'logs', '*.log'
        ]
        
        # Common architectural patterns
        self.architectural_patterns = {
            'mvc': ['model', 'view', 'controller'],
            'mvp': ['model', 'view', 'presenter'],
            'mvvm': ['model', 'view', 'viewmodel'],
            'repository': ['repository', 'repo'],
            'service': ['service', 'manager'],
            'factory': ['factory', 'builder'],
            'observer': ['observer', 'listener', 'subscriber'],
            'singleton': ['singleton'],
            'adapter': ['adapter', 'wrapper'],
            'decorator': ['decorator', 'wrapper']
        }
    
    async def scan_codebase(self, components: List[str], technologies: List[str]) -> CodebaseAnalysis:
        """Scan codebase and analyze relevant files."""
        
        self.logger.info("Starting codebase scan...")
        
        # Get all code files
        all_files = self._get_all_code_files()
        
        # Filter relevant files based on components and technologies
        relevant_files = self._filter_relevant_files(all_files, components, technologies)
        
        # Analyze file contents
        analyzed_files = []
        for file_path in relevant_files:
            analysis = await self._analyze_file(file_path)
            if analysis:
                analyzed_files.append(analysis)
        
        # Generate insights
        languages = self._count_languages(all_files)
        patterns = self._identify_patterns(analyzed_files)
        reusable = self._identify_reusable_components(analyzed_files)
        architecture = self._analyze_architecture(analyzed_files)
        
        analysis = CodebaseAnalysis(
            total_files=len(all_files),
            languages=languages,
            relevant_files=analyzed_files,
            suggested_patterns=patterns,
            reusable_components=reusable,
            architecture_insights=architecture
        )
        
        self.logger.info(f"Codebase scan complete: {len(analyzed_files)} relevant files found")
        return analysis
    
    def _get_all_code_files(self) -> List[str]:
        """Get all code files in the project."""
        files = []
        
        for root, dirs, filenames in os.walk(self.project_root):
            # Remove ignored directories
            dirs[:] = [d for d in dirs if not any(fnmatch.fnmatch(d, pattern) for pattern in self.ignore_patterns)]
            
            for filename in filenames:
                if not any(fnmatch.fnmatch(filename, pattern) for pattern in self.ignore_patterns):
                    file_path = os.path.join(root, filename)
                    if self._is_code_file(filename):
                        files.append(file_path)
        
        return files
    
    def _is_code_file(self, filename: str) -> bool:
        """Check if file is a code file."""
        for patterns in self.code_patterns.values():
            if any(fnmatch.fnmatch(filename, pattern) for pattern in patterns):
                return True
        return False
    
    def _get_file_language(self, filename: str) -> str:
        """Determine file language."""
        for language, patterns in self.code_patterns.items():
            if any(fnmatch.fnmatch(filename, pattern) for pattern in patterns):
                return language
        return 'unknown'
    
    def _filter_relevant_files(self, files: List[str], components: List[str], technologies: List[str]) -> List[str]:
        """Filter files relevant to the ticket."""
        relevant = []
        
        # Create search terms from components and technologies
        search_terms = set()
        for component in components:
            search_terms.update(component.split('_'))
        search_terms.update(technologies)
        
        for file_path in files:
            file_lower = file_path.lower()
            
            # Check if file path contains any search terms
            if any(term in file_lower for term in search_terms):
                relevant.append(file_path)
            
            # Check for common patterns
            filename = os.path.basename(file_path).lower()
            if any(term in filename for term in ['test', 'spec', 'config', 'util', 'helper']):
                relevant.append(file_path)
        
        return list(set(relevant))  # Remove duplicates
    
    async def _analyze_file(self, file_path: str) -> Optional[CodeFile]:
        """Analyze individual file."""
        try:
            stat = os.stat(file_path)
            language = self._get_file_language(os.path.basename(file_path))
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            functions = []
            classes = []
            imports = []
            complexity = 0
            
            # Language-specific analysis
            if language == 'python':
                functions, classes, imports, complexity = self._analyze_python_file(content)
            elif language in ['javascript', 'typescript']:
                functions, classes, imports, complexity = self._analyze_js_file(content)
            elif language == 'java':
                functions, classes, imports, complexity = self._analyze_java_file(content)
            
            return CodeFile(
                path=file_path,
                language=language,
                size=len(content),
                functions=functions,
                classes=classes,
                imports=imports,
                complexity_score=complexity,
                last_modified=stat.st_mtime
            )
            
        except Exception as e:
            self.logger.warning(f"Failed to analyze {file_path}: {e}")
            return None
    
    def _analyze_python_file(self, content: str) -> tuple:
        """Analyze Python file using AST."""
        try:
            tree = ast.parse(content)
            
            functions = []
            classes = []
            imports = []
            complexity = 0
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append(node.name)
                    complexity += self._calculate_complexity(node)
                elif isinstance(node, ast.ClassDef):
                    classes.append(node.name)
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        imports.extend([alias.name for alias in node.names])
                    else:
                        imports.append(node.module or '')
            
            return functions, classes, list(set(imports)), complexity
            
        except SyntaxError:
            return [], [], [], 0
    
    def _analyze_js_file(self, content: str) -> tuple:
        """Basic JavaScript/TypeScript analysis."""
        import re
        
        # Simple regex-based analysis for JS/TS
        function_pattern = r'(?:function\s+(\w+)|(\w+)\s*[:=]\s*(?:function|\([^)]*\)\s*=>))'
        class_pattern = r'class\s+(\w+)'
        import_pattern = r'(?:import.*from\s+[\'"]([^\'"]+)[\'"]|require\([\'"]([^\'"]+)[\'"]\))'
        
        functions = re.findall(function_pattern, content)
        functions = [f[0] or f[1] for f in functions if f[0] or f[1]]
        
        classes = re.findall(class_pattern, content)
        
        imports = re.findall(import_pattern, content)
        imports = [imp[0] or imp[1] for imp in imports if imp[0] or imp[1]]
        
        # Simple complexity based on control structures
        complexity = len(re.findall(r'\b(?:if|for|while|switch|catch)\b', content))
        
        return functions, classes, imports, complexity
    
    def _analyze_java_file(self, content: str) -> tuple:
        """Basic Java analysis."""
        import re
        
        # Simple regex-based analysis for Java
        method_pattern = r'(?:public|private|protected)?\s*(?:static)?\s*\w+\s+(\w+)\s*\([^)]*\)\s*\{'
        class_pattern = r'(?:public|private)?\s*class\s+(\w+)'
        import_pattern = r'import\s+([^;]+);'
        
        functions = re.findall(method_pattern, content)
        classes = re.findall(class_pattern, content)
        imports = re.findall(import_pattern, content)
        
        # Simple complexity based on control structures
        complexity = len(re.findall(r'\b(?:if|for|while|switch|catch)\b', content))
        
        return functions, classes, imports, complexity
    
    def _calculate_complexity(self, node) -> int:
        """Calculate cyclomatic complexity for AST node."""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity
    
    def _count_languages(self, files: List[str]) -> Dict[str, int]:
        """Count files by language."""
        languages = {}
        for file_path in files:
            language = self._get_file_language(os.path.basename(file_path))
            languages[language] = languages.get(language, 0) + 1
        return languages
    
    def _identify_patterns(self, files: List[CodeFile]) -> List[str]:
        """Identify architectural patterns in codebase."""
        patterns = []
        
        # Count pattern indicators
        pattern_counts = {pattern: 0 for pattern in self.architectural_patterns}
        
        for file in files:
            file_lower = file.path.lower()
            for pattern, indicators in self.architectural_patterns.items():
                if any(indicator in file_lower for indicator in indicators):
                    pattern_counts[pattern] += 1
        
        # Return patterns with significant presence
        for pattern, count in pattern_counts.items():
            if count >= 2:  # At least 2 files suggest this pattern
                patterns.append(pattern)
        
        return patterns
    
    def _identify_reusable_components(self, files: List[CodeFile]) -> List[str]:
        """Identify reusable components."""
        reusable = []
        
        # Look for utility/helper patterns
        utility_patterns = ['util', 'helper', 'common', 'shared', 'base', 'core']
        
        for file in files:
            filename = os.path.basename(file.path).lower()
            if any(pattern in filename for pattern in utility_patterns):
                reusable.append(file.path)
            
            # Look for files with many functions (likely utilities)
            if len(file.functions) > 5:
                reusable.append(file.path)
        
        return reusable
    
    def _analyze_architecture(self, files: List[CodeFile]) -> Dict[str, Any]:
        """Analyze overall architecture."""
        architecture = {
            'layers': [],
            'dependencies': {},
            'hotspots': [],
            'test_coverage': 0
        }
        
        # Identify layers
        layers = set()
        for file in files:
            path_parts = file.path.split(os.sep)
            if 'src' in path_parts:
                src_index = path_parts.index('src')
                if src_index + 1 < len(path_parts):
                    layers.add(path_parts[src_index + 1])
        
        architecture['layers'] = list(layers)
        
        # Identify hotspots (complex files)
        hotspots = sorted(files, key=lambda f: f.complexity_score, reverse=True)[:5]
        architecture['hotspots'] = [f.path for f in hotspots]
        
        # Estimate test coverage
        test_files = [f for f in files if 'test' in f.path.lower()]
        total_files = len([f for f in files if 'test' not in f.path.lower()])
        if total_files > 0:
            architecture['test_coverage'] = len(test_files) / total_files * 100
        
        return architecture
