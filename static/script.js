// AI Mentor Hub - Enhanced UI Interactions

// Wait for the DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize UI enhancements
    initSmoothScroll();
    initFadeInAnimations();
    initParallaxEffect();
    initMicroInteractions();
    initChatAutoScroll();
    initLoadingAnimations();
    
    // Add event listeners for dynamic content
    observeContentChanges();
});

// Enhanced smooth scrolling functionality with page transitions
function initSmoothScroll() {
    // Add smooth scrolling to all anchor links with enhanced transitions
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                // Add pre-scroll animation
                document.body.classList.add('page-transitioning');
                
                // Delay the scroll slightly for transition effect
                setTimeout(() => {
                    targetElement.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                    
                    // Remove transition class after animation completes
                    setTimeout(() => {
                        document.body.classList.remove('page-transitioning');
                    }, 500);
                }, 200);
            }
        });
    });
    
    // Make the whole document use smooth scrolling
    document.documentElement.style.scrollBehavior = 'smooth';
    
    // Add smooth page load transitions
    window.addEventListener('load', () => {
        document.body.classList.add('content-loaded');
    });
    
    // Add smooth transitions between sections
    const sections = document.querySelectorAll('section, .stChatMessage, .card-container');
    
    const sectionObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('section-visible');
            }
        });
    }, { threshold: 0.1 });
    
    sections.forEach(section => {
        sectionObserver.observe(section);
    });
}

// Enhanced animations for elements as they enter the viewport
function initFadeInAnimations() {
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.1
    };
    
    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                // Apply different animation styles based on element type
                const element = entry.target;
                
                // Add section-transition class to all animated elements
                element.classList.add('section-transition');
                
                // Apply specific animations based on element type or position
                if (element.classList.contains('stChatMessage')) {
                    // Alternate chat message animations
                    if (element.classList.contains('user')) {
                        element.classList.add('slide-in-right');
                    } else {
                        element.classList.add('slide-in-left');
                    }
                } 
                else if (element.tagName === 'H1' || element.tagName === 'H2') {
                    element.classList.add('fade-in-scale');
                }
                else if (element.classList.contains('card-container')) {
                    // Alternate card animations based on position
                    const index = Array.from(document.querySelectorAll('.card-container')).indexOf(element);
                    if (index % 2 === 0) {
                        element.classList.add('slide-in-left');
                    } else {
                        element.classList.add('slide-in-right');
                    }
                }
                else if (element.classList.contains('stButton')) {
                    element.classList.add('slide-in-up');
                }
                else if (element.classList.contains('stTextInput')) {
                    element.classList.add('slide-in-up');
                }
                else {
                    // Default animation
                    element.classList.add('fade-in');
                }
                
                observer.unobserve(element);
            }
        });
    }, observerOptions);
    
    // Observe elements that should animate
    const elementsToAnimate = document.querySelectorAll(
        '.stChatMessage, .card-container, .stButton, h1, h2, h3, .stTextInput, section, .stMarkdown, .stImage'
    );
    
    elementsToAnimate.forEach(el => {
        observer.observe(el);
    });
}

// Parallax effect for background layers
function initParallaxEffect() {
    window.addEventListener('mousemove', function(e) {
        const x = e.clientX / window.innerWidth;
        const y = e.clientY / window.innerHeight;
        
        document.querySelectorAll('.parallax-bg').forEach((layer, index) => {
            const depth = (index + 1) * 5;
            const moveX = (x * depth);
            const moveY = (y * depth);
            
            layer.style.transform = `translate(${moveX}px, ${moveY}px)`;
        });
    });
}

// Micro-interactions for buttons and interactive elements
function initMicroInteractions() {
    // Add ripple effect to buttons
    document.querySelectorAll('button').forEach(button => {
        button.addEventListener('click', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const ripple = document.createElement('span');
            ripple.className = 'ripple';
            ripple.style.left = `${x}px`;
            ripple.style.top = `${y}px`;
            
            this.appendChild(ripple);
            
            // Add a subtle scale effect to the button
            this.classList.add('button-clicked');
            setTimeout(() => {
                this.classList.remove('button-clicked');
                ripple.remove();
            }, 600);
        });
        
        // Scale effect on button press
        button.addEventListener('mousedown', function() {
            this.style.transform = 'scale(0.95)';
        });
        
        button.addEventListener('mouseup', function() {
            this.style.transform = 'scale(1)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
        
        // Add hover sound effect to buttons
        button.addEventListener('mouseenter', function() {
            playHoverSound('hover');
        });
        
        button.addEventListener('click', function() {
            playHoverSound('click');
        });
    });
    
    // Add focus effects to input fields
    const inputs = document.querySelectorAll('input, textarea');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentNode.classList.add('input-focused');
            playHoverSound('focus');
        });
        
        input.addEventListener('blur', function() {
            this.parentNode.classList.remove('input-focused');
        });
    });
    
    // Hover effects for cards
    document.querySelectorAll('.card-container').forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
            this.style.boxShadow = 'var(--shadow-lg)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = 'var(--shadow-md)';
        });
    });
}

// Play subtle UI sounds
function playHoverSound(type) {
    // Create audio context on first interaction
    if (!window.audioContext) {
        try {
            window.audioContext = new (window.AudioContext || window.webkitAudioContext)();
        } catch (e) {
            console.log('Web Audio API not supported');
            return;
        }
    }
    
    // Don't play sounds if audio context couldn't be created
    if (!window.audioContext) return;
    
    const oscillator = window.audioContext.createOscillator();
    const gainNode = window.audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(window.audioContext.destination);
    
    // Set very low volume
    gainNode.gain.value = 0.05;
    
    // Different sound types
    switch(type) {
        case 'hover':
            oscillator.type = 'sine';
            oscillator.frequency.value = 1200;
            gainNode.gain.value = 0.03;
            break;
        case 'click':
            oscillator.type = 'sine';
            oscillator.frequency.value = 800;
            gainNode.gain.value = 0.05;
            break;
        case 'focus':
            oscillator.type = 'sine';
            oscillator.frequency.value = 1000;
            gainNode.gain.value = 0.02;
            break;
        default:
            oscillator.frequency.value = 800;
    }
    
    // Very short sound duration
    oscillator.start();
    setTimeout(() => {
        oscillator.stop();
    }, type === 'click' ? 100 : 50);
}

// Auto-scroll to bottom of chat container when new messages arrive
function initChatAutoScroll() {
    // Find chat container
    const chatContainer = document.querySelector('.chat-container');
    if (chatContainer) {
        // Scroll to bottom initially
        chatContainer.scrollTop = chatContainer.scrollHeight;
        
        // Set up a mutation observer to detect new messages
        const observer = new MutationObserver(() => {
            chatContainer.scrollTop = chatContainer.scrollHeight;
        });
        
        // Start observing the chat container for added nodes
        observer.observe(chatContainer, { childList: true, subtree: true });
    }
}

// Loading animations for API responses
function initLoadingAnimations() {
    // Create loading animation element
    const createLoadingAnimation = () => {
        const loadingDiv = document.createElement('div');
        loadingDiv.className = 'loading-animation';
        loadingDiv.innerHTML = `
            <div class="loading-dot"></div>
            <div class="loading-dot"></div>
            <div class="loading-dot"></div>
        `;
        return loadingDiv;
    };
    
    // Find all spinner elements and replace with custom loading animation
    document.querySelectorAll('.stSpinner').forEach(spinner => {
        const loadingAnimation = createLoadingAnimation();
        spinner.parentNode.replaceChild(loadingAnimation, spinner);
    });
    
    // Create loading container if it doesn't exist
    if (!document.querySelector('.loading-container')) {
        const loadingContainer = document.createElement('div');
        loadingContainer.className = 'loading-container';
        loadingContainer.innerHTML = `
            <div class="loading-spinner"></div>
            <div>Processing your request...</div>
        `;
        
        // Insert after the chat input
        const chatInput = document.querySelector('.stTextInput');
        if (chatInput) {
            chatInput.parentNode.insertBefore(loadingContainer, chatInput.nextSibling);
        } else {
            // Fallback: append to body
            document.body.appendChild(loadingContainer);
        }
    }
    
    // Monitor for form submissions
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            // Show loading animation
            const loadingContainer = document.querySelector('.loading-container');
            if (loadingContainer) {
                loadingContainer.classList.add('visible');
                
                // Add shimmer effect to the last message
                const lastMessage = document.querySelector('.stChatMessage:last-child');
                if (lastMessage) {
                    lastMessage.classList.add('loading-shimmer');
                }
            }
        });
    });
    
    // Hide loading animation when new content appears
    const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
            if (mutation.addedNodes.length > 0) {
                // Check if a new chat message was added
                if (mutation.addedNodes[0].classList && 
                    mutation.addedNodes[0].classList.contains('stChatMessage')) {
                    
                    // Hide loading animations
                    const loadingContainer = document.querySelector('.loading-container');
                    if (loadingContainer) {
                        loadingContainer.classList.remove('visible');
                    }
                    
                    // Remove shimmer from all messages
                    document.querySelectorAll('.loading-shimmer').forEach(el => {
                        el.classList.remove('loading-shimmer');
                    });
                }
            }
        });
    });
    
    // Start observing the chat container
    const chatContainer = document.querySelector('.chat-container') || document.body;
    observer.observe(chatContainer, { childList: true, subtree: true });
}

// Observe DOM changes to apply effects to dynamically added content
function observeContentChanges() {
    const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
            if (mutation.addedNodes.length) {
                // Re-initialize effects for new elements
                initFadeInAnimations();
                initMicroInteractions();
                initLoadingAnimations();
            }
        });
    });
    
    // Start observing the document body for changes
    observer.observe(document.body, { childList: true, subtree: true });
}

// Add tooltip functionality
function addTooltip(element, text) {
    const tooltip = document.createElement('span');
    tooltip.className = 'tooltip-text';
    tooltip.textContent = text;
    
    element.classList.add('tooltip');
    element.appendChild(tooltip);
}

// Function to create and show notifications
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Remove after delay
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 3000);
}

// Function to handle image loading with fade-in effect
function handleImageLoad() {
    document.querySelectorAll('img').forEach(img => {
        // Add loading state
        img.classList.add('loading');
        
        // When image loads, remove loading state and add fade-in
        img.onload = function() {
            this.classList.remove('loading');
            this.classList.add('fade-in');
        };
        
        // If image is already loaded
        if (img.complete) {
            img.classList.remove('loading');
            img.classList.add('fade-in');
        }
    });
}

// Initialize image loading effects
handleImageLoad();