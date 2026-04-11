// Mobile Login Bug Fix - Ticket Gc4Guabh
// Fix for login button not responding on mobile devices

// Original issue: Click events not working on mobile
// Solution: Add touch event handlers and improve mobile compatibility

class MobileLoginFix {
    constructor() {
        this.initializeMobileHandlers();
    }
    
    initializeMobileHandlers() {
        const loginButton = document.getElementById('login-button');
        
        if (loginButton) {
            // Add both click and touch events for mobile compatibility
            loginButton.addEventListener('click', this.handleLogin.bind(this));
            loginButton.addEventListener('touchend', this.handleLogin.bind(this));
            
            // Prevent double-tap zoom on mobile
            loginButton.style.touchAction = 'manipulation';
            
            // Ensure button is properly sized for mobile
            loginButton.style.minHeight = '44px'; // iOS minimum touch target
            loginButton.style.minWidth = '44px';
        }
    }
    
    handleLogin(event) {
        // Prevent default behavior and event bubbling
        event.preventDefault();
        event.stopPropagation();
        
        // Ensure we don't process both click and touch
        if (event.type === 'touchend') {
            // Prevent the subsequent click event
            setTimeout(() => {
                event.target.style.pointerEvents = 'auto';
            }, 300);
            event.target.style.pointerEvents = 'none';
        }
        
        // Process login
        this.processLogin();
    }
    
    processLogin() {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        if (this.validateCredentials(username, password)) {
            // Show loading state
            this.showLoadingState();
            
            // Submit login request
            this.submitLogin(username, password);
        }
    }
    
    validateCredentials(username, password) {
        return username.trim() !== '' && password.trim() !== '';
    }
    
    showLoadingState() {
        const button = document.getElementById('login-button');
        button.textContent = 'Logging in...';
        button.disabled = true;
    }
    
    submitLogin(username, password) {
        // Actual login implementation would go here
        console.log('Login submitted for mobile user');
    }
}

// Initialize mobile login fix when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new MobileLoginFix();
});

// Export for testing
export { MobileLoginFix };
