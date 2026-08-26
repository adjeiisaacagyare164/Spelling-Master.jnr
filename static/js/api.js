/**
 * Spelling Master — API Service Wrapper
 * Handles server-side requests and errors.
 */

const API = {
    /**
     * Generic fetch helper that handles JSON encoding and decoding
     */
    async request(url, options = {}) {
        const defaultHeaders = {
            'Content-Type': 'application/json',
        };

        const config = {
            ...options,
            headers: {
                ...defaultHeaders,
                ...options.headers,
            },
        };

        if (config.body && typeof config.body === 'object') {
            config.body = JSON.stringify(config.body);
        }

        try {
            const response = await fetch(url, config);
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`API Error on ${url}:`, error);
            throw error;
        }
    },

    /**
     * Fetch player data
     */
    async getPlayer() {
        return this.request('/api/player');
    },

    /**
     * Save player data
     */
    async savePlayer(playerData) {
        return this.request('/api/player', {
            method: 'POST',
            body: playerData,
        });
    },

    /**
     * Reset player progress (start fresh)
     */
    async resetPlayer() {
        return this.request('/api/player/reset', { method: 'POST' });
    },

    /**
     * Set player name
     */
    async setPlayerName(name) {
        return this.request('/api/player/set-name', {
            method: 'POST',
            body: { name },
        });
    },

    /**
     * Fetch next word to display
     */
    async getNextWord(mode, level = 1) {
        let url = `/api/vocabulary/next?mode=${mode}`;
        if (mode === 'campaign') {
            url += `&level=${level}`;
        }
        return this.request(url);
    },

    /**
     * Validate an answer
     */
    async validateAnswer(wordId, answer, attempt, mode, isDaily, usedHints) {
        return this.request('/api/vocabulary/validate', {
            method: 'POST',
            body: {
                word_id: wordId,
                answer: answer,
                attempt: attempt,
                mode: mode,
                is_daily: isDaily,
                used_hints: usedHints,
            },
        });
    },

    /**
     * Skip the current word
     */
    async skipWord(wordId, mode) {
        return this.request('/api/vocabulary/skip', {
            method: 'POST',
            body: {
                word_id: wordId,
                mode: mode,
            },
        });
    },

    /**
     * Fetch hints for a word
     */
    async getHint(wordId, attemptsRemaining) {
        return this.request('/api/vocabulary/hint', {
            method: 'POST',
            body: {
                word_id: wordId,
                attempts_remaining: attemptsRemaining,
            },
        });
    },

    /**
     * Fetch vocabulary journal entries
     */
    async getJournal(category = '', search = '', sort = 'date') {
        const params = new URLSearchParams();
        if (category) params.append('category', category);
        if (search) params.append('search', search);
        if (sort) params.append('sort', sort);

        return this.request(`/api/journal?${params.toString()}`);
    },

    /**
     * Fetch achievements list
     */
    async getAchievements() {
        return this.request('/api/achievements');
    },

    /**
     * Fetch player statistics
     */
    async getStats() {
        return this.request('/api/stats');
    },

    /**
     * Fetch daily challenge availability and data
     */
    async getDailyChallenge() {
        return this.request('/api/daily-challenge');
    },

    /**
     * Fetch high scores
     */
    async getHighscores() {
        return this.request('/api/highscores');
    },

    /**
     * Fetch levels config
     */
    async getLevels() {
        return this.request('/api/levels');
    },

    /**
     * Fetch full dictionary details for a specific word
     */
    async enrichWord(word) {
        return this.request('/api/word/enrich', {
            method: 'POST',
            body: { word },
        });
    }
};
