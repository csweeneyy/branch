/**
 * BRANCH - Wiki Video Generator
 * Main JavaScript functionality for enhanced UX
 */

class BranchApp {
    constructor() {
        this.form = document.getElementById('mainForm');
        this.generateBtn = document.getElementById('generateBtn');
        this.loadingContainer = document.getElementById('loadingContainer');
        this.searchInput = document.querySelector('.search-input');
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupSmoothScrolling();
        this.setupFormValidation();
        this.setupLoadingStates();
        this.setupVideoControls();
    }

    setupEventListeners() {
        // Form submission
        if (this.form) {
            this.form.addEventListener('submit', (e) => this.handleFormSubmit(e));
        }

        // Input focus effects
        if (this.searchInput) {
            this.searchInput.addEventListener('focus', () => this.handleInputFocus());
            this.searchInput.addEventListener('blur', () => this.handleInputBlur());
            this.searchInput.addEventListener('input', () => this.handleInputChange());
        }

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboardShortcuts(e));

        // Window events
        window.addEventListener('scroll', () => this.handleScroll());
        window.addEventListener('resize', () => this.handleResize());
    }

    setupSmoothScrolling() {
        // Smooth scrolling for navigation links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', (e) => {
                e.preventDefault();
                const target = document.querySelector(anchor.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }

    setupFormValidation() {
        if (this.searchInput) {
            // Real-time validation
            this.searchInput.addEventListener('input', () => {
                this.validateInput();
            });
        }
    }

    setupLoadingStates() {
        // Simulate loading steps for better UX
        this.loadingSteps = [
            { id: 'step1', duration: 2000 },
            { id: 'step2', duration: 3000 },
            { id: 'step3', duration: 2000 }
        ];
    }

    setupVideoControls() {
        // Video autoplay and controls
        const video = document.getElementById('generatedVideo');
        if (video) {
            video.addEventListener('loadeddata', () => {
                this.handleVideoLoaded();
            });
            
            video.addEventListener('error', () => {
                this.handleVideoError();
            });
        }
    }

    handleFormSubmit(e) {
        e.preventDefault();
        
        const topic = this.searchInput.value.trim();
        if (!topic) {
            this.showError('Please enter a topic to generate a video.');
            return;
        }

        if (topic.length < 3) {
            this.showError('Please enter a topic with at least 3 characters.');
            return;
        }

        this.showLoadingState();
        this.form.submit();
    }

    handleInputFocus() {
        this.searchInput.parentElement.classList.add('focused');
    }

    handleInputBlur() {
        this.searchInput.parentElement.classList.remove('focused');
    }

    handleInputChange() {
        this.validateInput();
    }

    validateInput() {
        const topic = this.searchInput.value.trim();
        const isValid = topic.length >= 3;
        
        if (isValid) {
            this.clearError();
            this.searchInput.classList.remove('error');
        } else {
            this.searchInput.classList.add('error');
        }
    }

    handleKeyboardShortcuts(e) {
        // Ctrl/Cmd + Enter to submit form
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            e.preventDefault();
            if (this.form) {
                this.form.dispatchEvent(new Event('submit'));
            }
        }

        // Escape to clear input
        if (e.key === 'Escape' && this.searchInput === document.activeElement) {
            this.searchInput.value = '';
            this.searchInput.blur();
        }
    }

    handleScroll() {
        const navbar = document.querySelector('.navbar');
        if (navbar) {
            if (window.scrollY > 100) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        }
    }

    handleResize() {
        // Handle responsive adjustments
        this.adjustVideoSize();
    }

    showLoadingState() {
        if (this.loadingContainer) {
            this.loadingContainer.style.display = 'block';
            this.simulateLoadingSteps();
        }
        
        if (this.generateBtn) {
            this.generateBtn.disabled = true;
            this.generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';
        }
    }

    simulateLoadingSteps() {
        let currentStep = 0;
        
        const runStep = () => {
            if (currentStep < this.loadingSteps.length) {
                const step = this.loadingSteps[currentStep];
                const stepElement = document.getElementById(step.id);
                
                if (stepElement) {
                    stepElement.classList.add('active');
                }
                
                currentStep++;
                setTimeout(runStep, step.duration);
            }
        };
        
        runStep();
    }

    showError(message) {
        this.clearError();
        
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-container';
        errorDiv.innerHTML = `
            <i class="fas fa-exclamation-triangle"></i>
            <p>${message}</p>
        `;
        
        const form = document.querySelector('.search-form');
        if (form) {
            form.appendChild(errorDiv);
        }
    }

    clearError() {
        const existingError = document.querySelector('.error-container');
        if (existingError) {
            existingError.remove();
        }
    }

    handleVideoLoaded() {
        console.log('Video loaded successfully');
        // Add any video-specific functionality here
    }

    handleVideoError() {
        console.error('Video failed to load');
        this.showError('Failed to load the generated video. Please try again.');
    }

    adjustVideoSize() {
        const video = document.getElementById('generatedVideo');
        if (video) {
            // Ensure video is responsive
            const container = video.parentElement;
            const containerWidth = container.offsetWidth;
            const aspectRatio = 9 / 16; // Assuming vertical video format
            
            if (containerWidth < 600) {
                video.style.maxWidth = '100%';
                video.style.height = 'auto';
            }
        }
    }
}

// Utility functions
function downloadVideo() {
    const video = document.getElementById('generatedVideo');
    if (video && video.src) {
        const link = document.createElement('a');
        link.href = video.src;
        link.download = `branch-video-${Date.now()}.mp4`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}

function shareVideo() {
    const video = document.getElementById('generatedVideo');
    if (video && video.src) {
        if (navigator.share) {
            navigator.share({
                title: 'Check out this video I generated with BRANCH',
                url: window.location.href
            }).catch(err => console.log('Error sharing:', err));
        } else {
            // Fallback: copy URL to clipboard
            navigator.clipboard.writeText(window.location.href).then(() => {
                showNotification('Link copied to clipboard!');
            }).catch(() => {
                showNotification('Unable to copy link. Please share manually.');
            });
        }
    }
}

function generateAnother() {
    // Scroll to top and focus input
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    const input = document.querySelector('.search-input');
    if (input) {
        input.value = '';
        input.focus();
    }
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    // Add notification styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#10b981' : '#6366f1'};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 0.75rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-weight: 500;
        animation: slideIn 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-in';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .search-input.error {
        border-color: #ef4444 !important;
        box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1) !important;
    }
    
    .navbar.scrolled {
        background: rgba(255, 255, 255, 0.98);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .input-wrapper.focused .input-icon {
        color: #6366f1;
    }
`;
document.head.appendChild(style);

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new BranchApp();
});

// Service Worker registration for PWA capabilities (optional)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}

// Export for potential module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { BranchApp, downloadVideo, shareVideo, generateAnother };
}
