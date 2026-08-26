/**
 * Spelling Master — Game Screen Controller
 * Handles campaign levels, infinite mode, daily challenge gameplay loops.
 */

const Game = {
    // Game Session State
    state: {
        mode: 'campaign', // campaign, infinite, daily
        currentWord: null,
        attemptsRemaining: 5,
        attemptNumber: 1,
        usedHints: false,
        isDaily: false,
        dailyAvailable: true,
        wordLength: 0,
        currentInput: '',
    },

    /**
     * Initializer for game controls
     */
    init() {
        this.answerInput = document.getElementById('answer-input');
        this.submitBtn = document.getElementById('submit-answer-btn');
        this.skipBtn = document.getElementById('skip-word-btn');
        this.skipCostText = document.getElementById('skip-cost-display');

        // Input change listener to update word blanks in real-time
        if (this.answerInput) {
            this.answerInput.addEventListener('input', (e) => {
                this.updateLetterPlaceholders(e.target.value);
            });

            this.answerInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.submitAnswer();
                }
            });
        }

        if (this.submitBtn) {
            this.submitBtn.addEventListener('click', () => this.submitAnswer());
        }

        if (this.skipBtn) {
            this.skipBtn.addEventListener('click', () => this.skipWord());
        }
    },

    /**
     * Start a game mode session
     */
    async start(mode) {
        this.state.mode = mode;
        this.state.isDaily = (mode === 'daily');

        if (mode === 'daily') {
            await this.loadDailyChallenge();
        } else {
            await this.loadNextWord();
        }

        // Focus input
        setTimeout(() => {
            if (this.answerInput) {
                this.answerInput.value = '';
                this.answerInput.focus();
            }
        }, 100);
    },

    /**
     * Fetch and render next spelling challenge card
     */
    async loadNextWord() {
        try {
            const player = await API.getPlayer();
            const data = await API.getNextWord(this.state.mode, player.campaign.current_level);

            if (data.campaign_complete) {
                app.showScreen('campaign-complete-screen');
                return;
            }

            this.setupWordChallenge(data);
        } catch (error) {
            console.error("Failed to load next word:", error);
            alert("Error loading challenge. Fallback to offline mode.");
        }
    },

    /**
     * Load today's daily challenge word
     */
    async loadDailyChallenge() {
        try {
            const data = await API.getDailyChallenge();
            const dailyStreakCount = document.getElementById('daily-streak-count');
            if (dailyStreakCount) dailyStreakCount.innerText = data.streak || 0;

            if (!data.available) {
                document.getElementById('daily-challenge-area').style.display = 'none';
                document.getElementById('daily-completed-msg').style.display = 'block';
            } else {
                document.getElementById('daily-challenge-area').style.display = 'block';
                document.getElementById('daily-completed-msg').style.display = 'none';

                // Move challenge elements to Daily Challenge page container dynamically if needed
                const area = document.getElementById('daily-challenge-area');
                const card = document.getElementById('challenge-card');
                if (area && card) {
                    area.appendChild(card);
                }

                this.setupWordChallenge(data);
            }
        } catch (error) {
            console.error("Failed to load daily challenge:", error);
        }
    },

    /**
     * Map word structure metrics to the UI components
     */
    setupWordChallenge(data) {
        const wordData = data.word_data;
        this.state.currentWord = wordData.word_id;
        this.state.wordLength = wordData.word_length;
        this.state.attemptsRemaining = 5;
        this.state.attemptNumber = 1;
        this.state.usedHints = false;

        // Reset Inputs
        if (this.answerInput) {
            this.answerInput.value = '';
            this.answerInput.maxLength = this.state.wordLength;
        }

        // Render definition
        const defText = document.getElementById('definition-text');
        if (defText) defText.innerText = wordData.definition;

        // Render Category Badge
        const catBadge = document.getElementById('game-category-badge');
        if (catBadge) catBadge.innerText = wordData.category;

        // Render difficulty dots
        this.renderDifficulty(wordData.difficulty);

        // Blanks
        this.updateLetterPlaceholders('');

        // Progress metrics
        this.updateProgressUI(data);

        // Reset attempts display dots
        this.updateAttemptsUI();

        // Hide hint section
        const hintsArea = document.getElementById('hints-area');
        if (hintsArea) hintsArea.style.display = 'none';
        document.getElementById('hint-first').style.display = 'none';
        document.getElementById('hint-last').style.display = 'none';
        document.getElementById('hint-partial').style.display = 'none';
        document.getElementById('hint-strong').style.display = 'none';

        // Clear error feedbacks
        const feedback = document.getElementById('feedback-area');
        if (feedback) feedback.style.display = 'none';

        // Update Skip Cost Display
        this.updateSkipCost();
    },

    /**
     * Render difficulty dots (1-5 star complexity indicator)
     */
    renderDifficulty(level) {
        const dots = document.getElementById('diff-dots');
        if (!dots) return;
        dots.innerHTML = '';
        for (let i = 1; i <= 5; i++) {
            const dot = document.createElement('span');
            dot.classList.add('diff-dot');
            if (i <= level) dot.classList.add('active');
            dots.appendChild(dot);
        }
    },

    /**
     * Render interactive letter slot placeholders matching typed values
     */
    updateLetterPlaceholders(typedValue) {
        const container = document.getElementById('word-length-display');
        if (!container) return;

        container.innerHTML = '';
        const word = this.state.currentWord;

        for (let i = 0; i < this.state.wordLength; i++) {
            const letterSpan = document.createElement('span');
            letterSpan.classList.add('word-letter-placeholder');

            if (i < typedValue.length) {
                letterSpan.innerText = typedValue[i].toUpperCase();
                letterSpan.classList.add('filled');
            } else {
                // If a strong hint reveals this spot, display it
                const strongVal = document.getElementById('hint-strong-val');
                if (strongVal && strongVal.innerText) {
                    const letters = strongVal.innerText.split(' ');
                    if (letters[i] && letters[i] !== '_') {
                        letterSpan.innerText = letters[i];
                        letterSpan.classList.add('filled');
                        letterSpan.style.opacity = '0.6';
                    }
                }
            }
            container.appendChild(letterSpan);
        }
    },

    /**
     * Submit user's spelling input
     */
    async submitAnswer() {
        if (!this.answerInput) return;
        const answer = this.answerInput.value.trim();

        if (!answer) {
            Animations.shakeElement('challenge-card');
            return;
        }

        try {
            this.submitBtn.disabled = true;

            const res = await API.validateAnswer(
                this.state.currentWord,
                answer,
                this.state.attemptNumber,
                this.state.mode,
                this.state.isDaily,
                this.state.usedHints
            );

            if (res.correct) {
                // Play correct audio, run particles and display review
                Animations.playSound('correct');
                Animations.floatPoints(res.points_earned, 'game-screen');
                this.showReviewScreen(res);
            } else {
                // Wrong answer
                Animations.shakeElement('challenge-card');
                this.state.attemptsRemaining--;
                this.state.attemptNumber++;

                // Redraw life indicators
                this.updateAttemptsUI();

                if (res.failed) {
                    this.showFailedScreen(res);
                } else if (res.hints) {
                    // Update and show hint items
                    this.state.usedHints = true;
                    this.renderHints(res.hints);
                }

                // Focus input and select content
                if (this.answerInput) {
                    this.answerInput.value = '';
                    this.answerInput.focus();
                }
            }
        } catch (error) {
            console.error("Submission failed:", error);
        } finally {
            this.submitBtn.disabled = false;
        }
    },

    /**
     * Skip the word at a cost of 25% of current points
     */
    async skipWord() {
        if (confirm("Are you sure you want to skip? This will cost points!")) {
            try {
                const res = await API.skipWord(this.state.currentWord, this.state.mode);
                Animations.floatPoints(-res.cost, 'game-screen');

                const stats = await API.getStats();
                const player = await API.getPlayer();

                // Direct routing to next word
                if (this.state.mode === 'daily') {
                    app.showScreen('menu-screen');
                } else {
                    this.loadNextWord();
                }
            } catch (error) {
                console.error("Skipping failed:", error);
            }
        }
    },

    /**
     * Display Skip Cost dynamic text
     */
    async updateSkipCost() {
        try {
            const player = await API.getPlayer();
            // Calculate skip cost: 25% of score, clamped between 50 and 200
            const score = player.score;
            const cost = Math.max(50, Math.min(200, Math.floor(score * 0.25)));
            if (this.skipCostText) {
                this.skipCostText.innerText = `(-${cost} pts)`;
            }
        } catch (e) {
            console.error(e);
        }
    },

    /**
     * Update level progress tracker bar
     */
    updateProgressUI(data) {
        const levelText = document.getElementById('game-level');
        const scoreText = document.getElementById('game-score');
        const streakText = document.getElementById('game-streak');
        const progressFill = document.getElementById('game-progress-fill');
        const progressText = document.getElementById('game-progress-text');
        const fire = document.getElementById('streak-fire');

        if (this.state.mode === 'campaign') {
            if (levelText) levelText.innerText = data.level || 1;
            const done = data.words_done || 0;
            const req = data.words_required || 10;
            if (progressText) progressText.innerText = `${done} / ${req}`;
            if (progressFill) progressFill.style.width = `${(done / req) * 100}%`;

            const levelName = document.getElementById('game-level-name');
            if (levelName) levelName.innerText = data.level_name;
        } else if (this.state.mode === 'infinite') {
            if (levelText) levelText.innerText = "♾️";
            if (progressText) progressText.innerText = "Unlimited";
            if (progressFill) progressFill.style.width = "100%";

            const levelName = document.getElementById('game-level-name');
            if (levelName) levelName.innerText = "Infinite Mode";
        } else {
            if (levelText) levelText.innerText = "📅";
            if (progressText) progressText.innerText = "Challenge";
            if (progressFill) progressFill.style.width = "100%";

            const levelName = document.getElementById('game-level-name');
            if (levelName) levelName.innerText = "Daily Challenge";
        }

        // Scores and streak update
        API.getPlayer().then(player => {
            if (scoreText) scoreText.innerText = player.score;
            if (streakText) streakText.innerText = player.streak.current;
            if (fire) {
                fire.style.display = player.streak.current >= 5 ? 'inline' : 'none';
            }
        });
    },

    /**
     * Redraw the remaining attempt bubbles (5 dots)
     */
    updateAttemptsUI() {
        const dotsContainer = document.getElementById('attempts-dots');
        if (!dotsContainer) return;

        dotsContainer.innerHTML = '';
        for (let i = 1; i <= 5; i++) {
            const dot = document.createElement('div');
            dot.classList.add('attempt-dot');
            if (i > this.state.attemptsRemaining) {
                dot.classList.add('lost');
            }
            dotsContainer.appendChild(dot);
        }
    },

    /**
     * Render hints dynamically as attempts decrease
     */
    renderHints(hints) {
        const area = document.getElementById('hints-area');
        if (area) area.style.display = 'flex';

        if (hints.first_letter) {
            const el = document.getElementById('hint-first');
            const val = document.getElementById('hint-first-val');
            el.style.display = 'flex';
            val.innerText = hints.first_letter;
        }

        if (hints.last_letter) {
            const el = document.getElementById('hint-last');
            const val = document.getElementById('hint-last-val');
            el.style.display = 'flex';
            val.innerText = hints.last_letter;
        }

        if (hints.partial) {
            const el = document.getElementById('hint-partial');
            const val = document.getElementById('hint-partial-val');
            el.style.display = 'flex';
            val.innerText = hints.partial;
        }

        if (hints.strong_clue) {
            const el = document.getElementById('hint-strong');
            const val = document.getElementById('hint-strong-val');
            el.style.display = 'flex';
            val.innerText = hints.strong_clue;
            this.updateLetterPlaceholders(this.answerInput.value);
        }
    },

    /**
     * Display correct review screen modal
     */
    showReviewScreen(res) {
        const screen = document.getElementById('review-screen');
        if (!screen) return;

        // Populate fields
        document.getElementById('review-word-text').innerText = res.correct_word;
        document.getElementById('review-pos').innerText = res.review.part_of_speech ? `(${res.review.part_of_speech})` : '';
        document.getElementById('review-definition').innerText = res.review.definition;
        document.getElementById('review-category').innerText = res.review.category;
        document.getElementById('review-example').innerText = res.review.example || "No example sentence available.";

        // Set difficulty representation
        const diffSpan = document.getElementById('review-difficulty');
        if (diffSpan) {
            diffSpan.innerHTML = '';
            for (let i = 0; i < res.review.difficulty; i++) {
                diffSpan.innerHTML += '⭐';
            }
        }

        // Synonyms
        const synRow = document.getElementById('review-synonyms-row');
        const synText = document.getElementById('review-synonyms');
        if (res.review.synonyms && res.review.synonyms.length > 0) {
            synRow.style.display = 'block';
            synText.innerText = res.review.synonyms.join(', ');
        } else {
            synRow.style.display = 'none';
        }

        // Score summary
        document.getElementById('review-points').innerText = `+${res.points_earned}`;
        const bonusesBox = document.getElementById('review-bonuses');
        bonusesBox.innerHTML = '';

        if (res.bonuses && res.bonuses.length > 0) {
            res.bonuses.forEach(b => {
                const bonusEl = document.createElement('span');
                bonusEl.classList.add('bonus-item');
                bonusEl.innerText = b.message;
                bonusesBox.appendChild(bonusEl);
            });
        }

        // Cache state for level complete routing
        this.nextRouteState = {
            levelComplete: res.level_complete,
            campaignComplete: res.campaign_complete,
            newAchievements: res.new_achievements,
        };

        app.showScreen('review-screen');
    },

    /**
     * Display word revealed screen on failure
     */
    showFailedScreen(res) {
        document.getElementById('failed-word-text').innerText = res.reveal.word;
        document.getElementById('failed-definition').innerText = res.reveal.definition;
        document.getElementById('failed-example').innerText = res.reveal.example || "No example sentence available.";

        this.nextRouteState = {
            levelComplete: false,
            campaignComplete: false,
            newAchievements: [],
        };

        app.showScreen('failed-screen');
    },

    /**
     * Transition forward from review / failed views
     */
    async continueAfterReview() {
        const state = this.nextRouteState;

        // Process unlocked achievement popups sequentially
        if (state && state.newAchievements && state.newAchievements.length > 0) {
            state.newAchievements.forEach(ach => {
                Animations.showAchievementPopup(ach.name, ach.icon);
            });
        }

        if (state && state.campaignComplete) {
            Animations.playSound('level_complete');
            app.showScreen('campaign-complete-screen');
            await this.updateCampaignCompleteUI();
        } else if (state && state.levelComplete) {
            Animations.playSound('level_complete');
            app.showScreen('level-complete-screen');
            await this.updateLevelCompleteUI();
        } else {
            if (this.state.mode === 'daily') {
                app.showScreen('menu-screen');
            } else {
                app.showScreen('game-screen');
                this.loadNextWord();
            }
        }
    },

    /**
     * Draw level complete stats card details
     */
    async updateLevelCompleteUI() {
        try {
            const player = await API.getPlayer();
            // Get completed level index (current level has updated, so look at current - 1)
            const completedLvl = player.campaign.current_level - 1;
            const lvlData = player.campaign.levels[completedLvl.toString()];

            document.getElementById('lc-level-name').innerText = `Level ${completedLvl} Complete!`;
            document.getElementById('lc-score').innerText = lvlData ? lvlData.score : 0;
            document.getElementById('lc-words').innerText = player.journal.length;

            Animations.celebrate('confetti-container');
        } catch (e) {
            console.error(e);
        }
    },

    /**
     * Draw campaign completed details screen
     */
    async updateCampaignCompleteUI() {
        try {
            const player = await API.getPlayer();
            document.getElementById('cc-total-score').innerText = player.score;
            document.getElementById('cc-total-words').innerText = player.journal.length;
            document.getElementById('cc-best-streak').innerText = player.streak.best;
            document.getElementById('cc-achievements').innerText = Object.values(player.achievements).filter(a => a.unlocked).length;
            document.getElementById('cc-rank').innerText = player.rank;
        } catch (e) {
            console.error(e);
        }
    }
};
