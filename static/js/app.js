/**
 * Spelling Master — Main Application Coordinator (SPA Controller)
 */

const app = {
    // Current Active Screen ID
    currentScreen: 'loading-screen',

    /**
     * Start the application lifecycle
     */
    async init() {
        // Init Services
        Game.init();
        Journal.init();

        // Register Global Event Listeners
        this.bindEvents();

        // Load Settings and Initialize Audio
        const player = await API.getPlayer();
        Animations.init(player.settings.sound, player.settings.animations);
        this.applySettingsUI(player.settings);

        // Simulated loader transition
        const bar = document.getElementById('loading-bar');
        if (bar) {
            bar.style.width = '100%';
            setTimeout(() => {
                this.routeUser(player);
            }, 600);
        } else {
            this.routeUser(player);
        }
    },

    /**
     * Route user based on login state
     */
    routeUser(player) {
        if (player.profile && player.profile.name) {
            // Welcome back screen
            this.showScreen('welcome-screen');
            Menu.showWelcomeBack(player);
        } else {
            // First time login
            this.showScreen('welcome-screen');
            document.getElementById('new-player-section').style.display = 'block';
            document.getElementById('returning-player-section').style.display = 'none';
        }
    },

    /**
     * Bind all global navigation button clicks
     */
    bindEvents() {
        // Welcome Page Start Adventure button
        const startAdventureBtn = document.getElementById('start-adventure-btn');
        if (startAdventureBtn) {
            startAdventureBtn.addEventListener('click', () => this.registerNewPlayer());
        }

        // Welcome Page Continue Button
        const continueGameBtn = document.getElementById('continue-game-btn');
        if (continueGameBtn) {
            continueGameBtn.addEventListener('click', () => this.enterMainMenu());
        }

        // Welcome Page Start Over Button
        const newGameBtn = document.getElementById('new-game-btn');
        if (newGameBtn) {
            newGameBtn.addEventListener('click', () => this.confirmResetProgress());
        }

        // Back to Menu buttons
        const backButtons = [
            { btn: 'game-back-btn', confirmNeeded: true },
            { btn: 'journal-back-btn', confirmNeeded: false },
            { btn: 'achievements-back-btn', confirmNeeded: false },
            { btn: 'stats-back-btn', confirmNeeded: false },
            { btn: 'highscores-back-btn', confirmNeeded: false },
            { btn: 'settings-back-btn', confirmNeeded: false },
            { btn: 'daily-back-btn', confirmNeeded: false }
        ];

        backButtons.forEach(config => {
            const btnEl = document.getElementById(config.btn);
            if (btnEl) {
                btnEl.addEventListener('click', () => {
                    if (config.confirmNeeded && Game.state.mode === 'campaign') {
                        if (confirm("Leave this word? You will lose progress on the current word.")) {
                            this.showScreen('menu-screen');
                        }
                    } else {
                        this.showScreen('menu-screen');
                    }
                });
            }
        });

        // Main Menu Nav Items
        const menuItems = document.querySelectorAll('.menu-item');
        menuItems.forEach(item => {
            item.addEventListener('click', (e) => {
                const action = item.getAttribute('data-action');
                this.handleMenuNavigation(action);
            });
        });

        // Review Continue button
        const reviewContBtn = document.getElementById('review-continue-btn');
        if (reviewContBtn) {
            reviewContBtn.addEventListener('click', () => Game.continueAfterReview());
        }

        // Failed Continue button
        const failedContBtn = document.getElementById('failed-continue-btn');
        if (failedContBtn) {
            failedContBtn.addEventListener('click', () => Game.continueAfterReview());
        }

        // Level Complete Continue button
        const lcContBtn = document.getElementById('lc-continue-btn');
        if (lcContBtn) {
            lcContBtn.addEventListener('click', () => {
                this.showScreen('game-screen');
                Game.loadNextWord();
            });
        }

        // Campaign Complete buttons
        const ccInfiniteBtn = document.getElementById('cc-infinite-btn');
        if (ccInfiniteBtn) {
            ccInfiniteBtn.addEventListener('click', () => {
                this.showScreen('game-screen');
                Game.start('infinite');
            });
        }

        const ccMenuBtn = document.getElementById('cc-menu-btn');
        if (ccMenuBtn) {
            ccMenuBtn.addEventListener('click', () => this.showScreen('menu-screen'));
        }

        // Settings toggles
        const animToggle = document.getElementById('setting-animations');
        if (animToggle) {
            animToggle.addEventListener('change', (e) => this.updateSettingItem('animations', e.target.checked));
        }

        const soundToggle = document.getElementById('setting-sound');
        if (soundToggle) {
            soundToggle.addEventListener('change', (e) => this.updateSettingItem('sound', e.target.checked));
        }

        // Reset Settings button
        const resetProgressBtn = document.getElementById('reset-game-btn');
        if (resetProgressBtn) {
            resetProgressBtn.addEventListener('click', () => this.confirmResetProgress());
        }
    },

    /**
     * Transition visibility to a specific screen container
     */
    showScreen(screenId) {
        // Toggle screen class active
        const screens = document.querySelectorAll('.screen');
        screens.forEach(s => s.classList.remove('active'));

        const target = document.getElementById(screenId);
        if (target) {
            target.classList.add('active');
            this.currentScreen = screenId;
        }

        // Change layout palette based on screen focus
        this.updateThemePalette();
    },

    /**
     * Apply active CSS properties matching campaign level themes
     */
    async updateThemePalette() {
        const body = document.body;

        if (this.currentScreen === 'game-screen') {
            const player = await API.getPlayer();
            if (Game.state.mode === 'infinite') {
                // Pick random theme
                const themes = ["neon-blue", "neon-purple", "matrix-green", "light-scholar", "cyber-fusion"];
                const randomTheme = themes[Math.floor(Math.random() * themes.length)];
                body.setAttribute('data-theme', randomTheme);
            } else if (Game.state.mode === 'campaign') {
                const lvl = player.campaign.current_level;
                const levelThemes = {
                    1: 'neon-blue',
                    2: 'neon-purple',
                    3: 'matrix-green',
                    4: 'light-scholar',
                    5: 'cyber-fusion'
                };
                body.setAttribute('data-theme', levelThemes[lvl] || 'neon-blue');
            } else {
                body.setAttribute('data-theme', 'neon-purple');
            }
        } else {
            // General pages theme default
            body.setAttribute('data-theme', 'neon-blue');
        }
    },

    /**
     * Create user profile
     */
    async registerNewPlayer() {
        const input = document.getElementById('player-name-input');
        if (!input) return;
        const name = input.value.trim();

        if (!name) {
            Animations.shakeElement('new-player-section');
            return;
        }

        try {
            const player = await API.setPlayerName(name);
            this.enterMainMenu();
        } catch (e) {
            console.error(e);
        }
    },

    /**
     * Enter Menu Screen and refresh dashboard
     */
    async enterMainMenu() {
        const player = await API.getPlayer();
        const stats = await API.getStats();

        Menu.updateDashboard(player, stats);
        this.showScreen('menu-screen');
    },

    /**
     * Handle main menu dashboard routing actions
     */
    async handleMenuNavigation(action) {
        Animations.playSound('click');

        if (action === 'start-game') {
            this.showScreen('game-screen');
            Game.start('campaign');
        } else if (action === 'infinite-mode') {
            const player = await API.getPlayer();
            if (player.infinite_mode && player.infinite_mode.unlocked) {
                this.showScreen('game-screen');
                Game.start('infinite');
            } else {
                alert("Complete Level 5 to unlock Infinite Mode!");
            }
        } else if (action === 'daily-challenge') {
            this.showScreen('daily-screen');
            Game.start('daily');
        } else if (action === 'journal') {
            this.showScreen('journal-screen');
            Journal.populateCategories();
            Journal.refreshList();
        } else if (action === 'achievements') {
            this.showScreen('achievements-screen');
            Achievements.refreshGrid();
        } else if (action === 'stats') {
            this.showScreen('stats-screen');
            Stats.refreshDashboard();
        } else if (action === 'highscores') {
            this.showScreen('highscores-screen');
            this.refreshHighscores();
        } else if (action === 'settings') {
            this.showScreen('settings-screen');
        }
    },

    /**
     * Load score logs and draw dashboard
     */
    async refreshHighscores() {
        const list = document.getElementById('highscores-list');
        if (!list) return;

        try {
            const data = await API.getHighscores();
            const oldRows = list.querySelectorAll('.highscore-row');
            oldRows.forEach(r => r.remove());

            if (data.high_scores.length === 0) {
                list.querySelector('.highscores-empty').style.display = 'block';
                return;
            }

            list.querySelector('.highscores-empty').style.display = 'none';

            data.high_scores.forEach((entry, idx) => {
                const row = document.createElement('div');
                row.classList.add('highscore-row');

                let medal = `${idx + 1}`;
                if (idx === 0) medal = '🥇';
                if (idx === 1) medal = '🥈';
                if (idx === 2) medal = '🥉';

                row.innerHTML = `
                    <span class="highscore-rank">${medal}</span>
                    <span class="highscore-name">${entry.name}</span>
                    <span class="highscore-learned">${entry.words_learned} words learned</span>
                    <span class="highscore-score accent">${entry.score} pts</span>
                `;
                list.appendChild(row);
            });
        } catch (e) {
            console.error(e);
        }
    },

    /**
     * Bind checkbox toggle states
     */
    applySettingsUI(settings) {
        const anim = document.getElementById('setting-animations');
        const sound = document.getElementById('setting-sound');

        if (anim) anim.checked = settings.animations;
        if (sound) sound.checked = settings.sound;
    },

    /**
     * Update settings preferences to player profile via API
     */
    async updateSettingItem(key, value) {
        try {
            const player = await API.getPlayer();
            player.settings[key] = value;
            await API.savePlayer(player);

            Animations.updateSettings(player.settings.sound, player.settings.animations);
        } catch (e) {
            console.error(e);
        }
    },

    /**
     * Open confirmation modal to restart progress stats
     */
    confirmResetProgress() {
        const modal = document.getElementById('confirm-dialog');
        const yes = document.getElementById('confirm-yes');
        const no = document.getElementById('confirm-no');
        const title = document.getElementById('confirm-title');
        const msg = document.getElementById('confirm-message');

        if (!modal || !yes || !no) return;

        title.innerText = "Reset Progress";
        msg.innerText = "Are you sure you want to delete your profile? This will permanently delete your stats, journal, and score!";
        modal.style.display = 'flex';

        const handleYes = async () => {
            modal.style.display = 'none';
            await API.resetPlayer();
            window.location.reload();
        };

        const handleNo = () => {
            modal.style.display = 'none';
            yes.removeEventListener('click', handleYes);
            no.removeEventListener('click', handleNo);
        };

        yes.addEventListener('click', handleYes);
        no.addEventListener('click', handleNo);
    }
};

// Start application coordinator when page loads
window.addEventListener('DOMContentLoaded', () => {
    app.init();
});
