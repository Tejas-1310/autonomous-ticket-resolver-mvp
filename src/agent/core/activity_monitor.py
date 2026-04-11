"""
Activity Monitor - Monitors file system and development activity
"""

import asyncio
import logging
import os
import time
from pathlib import Path
from typing import Dict, List, Set
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import git


class ActivityEventHandler(FileSystemEventHandler):
    """Handler for file system events."""
    
    def __init__(self, activity_monitor):
        self.activity_monitor = activity_monitor
        self.logger = logging.getLogger(__name__)
    
    def on_modified(self, event):
        if not event.is_directory:
            self.activity_monitor.record_file_change(event.src_path, 'modified')
    
    def on_created(self, event):
        if not event.is_directory:
            self.activity_monitor.record_file_change(event.src_path, 'created')
    
    def on_deleted(self, event):
        if not event.is_directory:
            self.activity_monitor.record_file_change(event.src_path, 'deleted')


class ActivityMonitor:
    """Monitors development activity including file changes and git operations."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.monitoring = False
        self.observer = None
        self.current_ticket = None
        
        # Activity tracking
        self.file_changes = []
        self.git_commits = []
        self.last_activity_time = None
        
        # Configuration
        self.watch_paths = config.get('watch_paths', ['.'])
        self.file_patterns = config.get('file_patterns', ['*.py', '*.js', '*.java', '*.cs'])
        self.ignore_patterns = config.get('ignore_patterns', ['node_modules', '.git', '__pycache__'])
        
    async def start_monitoring(self, ticket_id: str) -> None:
        """Start monitoring file system activity."""
        try:
            self.current_ticket = ticket_id
            self.monitoring = True
            
            # Setup file system watcher
            self.observer = Observer()
            event_handler = ActivityEventHandler(self)
            
            for watch_path in self.watch_paths:
                if os.path.exists(watch_path):
                    self.observer.schedule(event_handler, watch_path, recursive=True)
                    self.logger.info(f"Watching {watch_path} for changes")
            
            self.observer.start()
            self.logger.info(f"Started monitoring activity for ticket {ticket_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to start monitoring: {e}")
            raise
    
    async def stop_monitoring(self) -> None:
        """Stop monitoring file system activity."""
        try:
            self.monitoring = False
            
            if self.observer:
                self.observer.stop()
                self.observer.join()
                self.observer = None
            
            self.logger.info("Stopped monitoring activity")
            
        except Exception as e:
            self.logger.error(f"Failed to stop monitoring: {e}")
    
    def record_file_change(self, file_path: str, change_type: str) -> None:
        """Record a file change event."""
        try:
            # Filter out ignored patterns
            if self._should_ignore_file(file_path):
                return
            
            # Check if file matches our patterns
            if not self._matches_file_patterns(file_path):
                return
            
            change_event = {
                'file_path': file_path,
                'change_type': change_type,
                'timestamp': time.time(),
                'ticket_id': self.current_ticket
            }
            
            self.file_changes.append(change_event)
            self.last_activity_time = time.time()
            
            self.logger.debug(f"Recorded {change_type} for {file_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to record file change: {e}")
    
    async def get_recent_activity(self, since_minutes: int = 30) -> Dict:
        """Get recent activity since specified minutes ago."""
        try:
            cutoff_time = time.time() - (since_minutes * 60)
            
            # Filter recent file changes
            recent_files = [
                change for change in self.file_changes
                if change['timestamp'] > cutoff_time
            ]
            
            # Get recent git commits
            recent_commits = await self._get_recent_commits(since_minutes)
            
            # Calculate activity metrics
            activity = {
                'file_changes': recent_files,
                'git_commits': recent_commits,
                'files_modified': len(set(change['file_path'] for change in recent_files)),
                'total_changes': len(recent_files),
                'commit_count': len(recent_commits),
                'activity_detected': len(recent_files) > 0 or len(recent_commits) > 0,
                'last_activity': self.last_activity_time
            }
            
            return activity
            
        except Exception as e:
            self.logger.error(f"Failed to get recent activity: {e}")
            return {}
    
    async def _get_recent_commits(self, since_minutes: int) -> List[Dict]:
        """Get recent git commits."""
        try:
            commits = []
            
            # Find git repository
            for watch_path in self.watch_paths:
                try:
                    repo = git.Repo(watch_path, search_parent_directories=True)
                    
                    # Get commits from the last specified minutes
                    since_time = time.time() - (since_minutes * 60)
                    
                    for commit in repo.iter_commits(max_count=10):
                        commit_time = commit.committed_date
                        
                        if commit_time > since_time:
                            commit_info = {
                                'hash': commit.hexsha[:8],
                                'message': commit.message.strip(),
                                'timestamp': commit_time,
                                'author': commit.author.name,
                                'files_changed': len(commit.stats.files)
                            }
                            commits.append(commit_info)
                    
                    break  # Use first valid repo found
                    
                except git.exc.InvalidGitRepositoryError:
                    continue
            
            return commits
            
        except Exception as e:
            self.logger.error(f"Failed to get git commits: {e}")
            return []
    
    def _should_ignore_file(self, file_path: str) -> bool:
        """Check if file should be ignored based on patterns."""
        file_path_lower = file_path.lower()
        
        for pattern in self.ignore_patterns:
            if pattern.lower() in file_path_lower:
                return True
        
        return False
    
    def _matches_file_patterns(self, file_path: str) -> bool:
        """Check if file matches our monitoring patterns."""
        if not self.file_patterns:
            return True  # Monitor all files if no patterns specified
        
        file_ext = Path(file_path).suffix
        
        for pattern in self.file_patterns:
            if pattern.startswith('*.'):
                pattern_ext = pattern[1:]  # Remove the *
                if file_ext == pattern_ext:
                    return True
            elif pattern in file_path:
                return True
        
        return False
    
    async def is_monitoring(self) -> bool:
        """Check if monitoring is currently active."""
        return self.monitoring and self.observer is not None
    
    async def get_activity_summary(self) -> Dict:
        """Get a summary of all recorded activity."""
        try:
            total_files = len(set(change['file_path'] for change in self.file_changes))
            total_changes = len(self.file_changes)
            
            # Group changes by file type
            file_types = {}
            for change in self.file_changes:
                ext = Path(change['file_path']).suffix or 'no_extension'
                file_types[ext] = file_types.get(ext, 0) + 1
            
            return {
                'total_files_modified': total_files,
                'total_changes': total_changes,
                'file_types': file_types,
                'monitoring_active': await self.is_monitoring(),
                'current_ticket': self.current_ticket,
                'last_activity': self.last_activity_time
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get activity summary: {e}")
            return {}
