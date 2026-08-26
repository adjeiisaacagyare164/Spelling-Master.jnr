/**
 * Spelling Master — Visual Animations & Sound Effects
 */

const Animations = {
    // Config values
    settings: {
        sound: true,
        animations: true,
    },

    // Audio context or HTML Audio element store
    sounds: {},

    /**
     * Initialize sounds & settings
     */
    init(soundEnabled = true, animationsEnabled = true) {
        this.settings.sound = soundEnabled;
        this.settings.animations = animationsEnabled;

        // Initialize audio synthesizer elements or basic audio oscillators to keep it offline-friendly
        try {
            this.audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        } catch (e) {
            console.warn("Web Audio API not supported", e);
        }
    },

    updateSettings(sound, animations) {
        this.settings.sound = sound;
        this.settings.animations = animations;
    },

    /**
     * Synthesize game sounds offline (no external assets needed)
     */
    playSound(type) {
        if (!this.settings.sound || !this.audioCtx) return;

        // Resume AudioContext if suspended (browser security)
        if (this.audioCtx.state === 'suspended') {
            this.audioCtx.resume();
        }

        const osc = this.audioCtx.createOscillator();
        const gain = this.audioCtx.createGain();
        osc.connect(gain);
        gain.connect(this.audioCtx.destination);

        const now = this.audioCtx.currentTime;

        if (type === 'correct') {
            // Arpeggio up
            osc.type = 'triangle';
            gain.gain.setValueAtTime(0, now);
            gain.gain.linearRampToValueAtTime(0.15, now + 0.05);
            gain.gain.exponentialRampToValueAtTime(0.01, now + 0.4);

            osc.frequency.setValueAtTime(523.25, now); // C5
            osc.frequency.setValueAtTime(659.25, now + 0.08); // E5
            osc.frequency.setValueAtTime(783.99, now + 0.16); // G5
            osc.frequency.setValueAtTime(1046.50, now + 0.24); // C6

            osc.start(now);
            osc.stop(now + 0.4);
        } else if (type === 'wrong') {
            // Sad slides down
            osc.type = 'sawtooth';
            gain.gain.setValueAtTime(0, now);
            gain.gain.linearRampToValueAtTime(0.1, now + 0.05);
            gain.gain.exponentialRampToValueAtTime(0.01, now + 0.35);

            osc.frequency.setValueAtTime(220, now); // A3
            osc.frequency.linearRampToValueAtTime(147, now + 0.3); // D3

            osc.start(now);
            osc.stop(now + 0.35);
        } else if (type === 'click') {
            // Quiet pop
            osc.type = 'sine';
            gain.gain.setValueAtTime(0, now);
            gain.gain.linearRampToValueAtTime(0.05, now + 0.01);
            gain.gain.exponentialRampToValueAtTime(0.01, now + 0.1);

            osc.frequency.setValueAtTime(600, now);
            osc.frequency.exponentialRampToValueAtTime(200, now + 0.1);

            osc.start(now);
            osc.stop(now + 0.1);
        } else if (type === 'achievement') {
            // Chime melody
            osc.type = 'sine';
            gain.gain.setValueAtTime(0, now);
            gain.gain.linearRampToValueAtTime(0.15, now + 0.05);
            gain.gain.exponentialRampToValueAtTime(0.01, now + 0.6);

            osc.frequency.setValueAtTime(587.33, now); // D5
            osc.frequency.setValueAtTime(659.25, now + 0.1); // E5
            osc.frequency.setValueAtTime(880.00, now + 0.2); // A5
            osc.frequency.setValueAtTime(987.77, now + 0.3); // B5
            osc.frequency.setValueAtTime(1318.51, now + 0.4); // E6

            osc.start(now);
            osc.stop(now + 0.6);
        } else if (type === 'level_complete') {
            // Major chord fanfare
            osc.type = 'triangle';
            gain.gain.setValueAtTime(0, now);
            gain.gain.linearRampToValueAtTime(0.2, now + 0.05);
            gain.gain.exponentialRampToValueAtTime(0.01, now + 0.8);

            osc.frequency.setValueAtTime(261.63, now); // C4
            osc.frequency.setValueAtTime(329.63, now + 0.1); // E4
            osc.frequency.setValueAtTime(392.00, now + 0.2); // G4
            osc.frequency.setValueAtTime(523.25, now + 0.3); // C5
            osc.frequency.setValueAtTime(659.25, now + 0.4); // E5
            osc.frequency.setValueAtTime(1046.50, now + 0.5); // C6

            osc.start(now);
            osc.stop(now + 0.8);
        }
    },

    /**
     * Card Shake Animation (for incorrect responses)
     */
    shakeElement(elementId) {
        if (!this.settings.animations) return;
        const el = document.getElementById(elementId);
        if (!el) return;

        el.style.animation = 'none';
        // Trigger a reflow
        void el.offsetHeight;
        el.style.animation = 'shake 0.4s ease';

        this.playSound('wrong');
    },

    /**
     * Unlocked Achievement Slide Popup overlay
     */
    showAchievementPopup(name, icon) {
        const popup = document.getElementById('achievement-popup');
        const achIcon = document.getElementById('popup-ach-icon');
        const achName = document.getElementById('popup-ach-name');

        if (!popup || !achIcon || !achName) return;

        achIcon.innerText = icon;
        achName.innerText = name;

        popup.style.display = 'block';
        this.playSound('achievement');

        // Automatic slide out after 4 seconds
        setTimeout(() => {
            popup.style.animation = 'none';
            void popup.offsetHeight;
            popup.style.animation = 'slideInUp 0.5s reverse cubic-bezier(0.175, 0.885, 0.32, 1.275)';

            setTimeout(() => {
                popup.style.display = 'none';
                popup.style.animation = '';
            }, 500);
        }, 4000);
    },

    /**
     * Spawn Particle Confetti Celebrating levels/milestones
     */
    celebrate(containerId) {
        if (!this.settings.animations) return;
        const container = document.getElementById(containerId);
        if (!container) return;

        container.innerHTML = '';
        const particleCount = 60;
        const colors = ['#00d4ff', '#c084fc', '#39ff14', '#ffb627', '#ff007f'];

        for (let i = 0; i < particleCount; i++) {
            const particle = document.createElement('div');
            particle.classList.add('confetti-particle');

            // Randomize styling
            const color = colors[Math.floor(Math.random() * colors.length)];
            const left = Math.random() * 100;
            const size = Math.random() * 8 + 4;
            const delay = Math.random() * 1.5;
            const duration = Math.random() * 2 + 1;

            particle.style.cssText = `
                position: absolute;
                top: -10px;
                left: ${left}%;
                width: ${size}px;
                height: ${size}px;
                background: ${color};
                border-radius: 50%;
                opacity: ${Math.random()};
                z-index: 100;
                pointer-events: none;
                transform: rotate(${Math.random() * 360}deg);
                animation: confettiFall ${duration}s ${delay}s linear forwards;
            `;
            container.appendChild(particle);
        }

        // Add confetti stylesheet rules dynamically if not in styles.css
        if (!document.getElementById('confetti-style')) {
            const style = document.createElement('style');
            style.id = 'confetti-style';
            style.innerHTML = `
                @keyframes confettiFall {
                    0% { transform: translateY(0) rotate(0deg); opacity: 1; }
                    100% { transform: translateY(600px) rotate(720deg); opacity: 0; }
                }
            `;
            document.head.appendChild(style);
        }
    },

    /**
     * Overlay floaty indicators for points won/lost
     */
    floatPoints(scoreDelta, targetElementId) {
        if (!this.settings.animations) return;
        const target = document.getElementById(targetElementId);
        if (!target) return;

        const floatNode = document.createElement('div');
        floatNode.innerText = scoreDelta > 0 ? `+${scoreDelta}` : scoreDelta;
        floatNode.style.cssText = `
            position: absolute;
            top: 10%;
            left: 50%;
            transform: translate(-50%, 0);
            color: ${scoreDelta > 0 ? 'var(--success)' : 'var(--error)'};
            font-family: var(--font-display);
            font-size: 1.8rem;
            font-weight: 800;
            text-shadow: 0 0 10px ${scoreDelta > 0 ? 'var(--success-glow)' : 'var(--error-glow)'};
            z-index: 100;
            pointer-events: none;
            animation: floatAway 1.2s ease-out forwards;
        `;

        if (!document.getElementById('float-style')) {
            const style = document.createElement('style');
            style.id = 'float-style';
            style.innerHTML = `
                @keyframes floatAway {
                    0% { transform: translate(-50%, 0); opacity: 1; }
                    100% { transform: translate(-50%, -60px); opacity: 0; }
                }
            `;
            document.head.appendChild(style);
        }

        target.appendChild(floatNode);
        setTimeout(() => floatNode.remove(), 1200);
    }
};
