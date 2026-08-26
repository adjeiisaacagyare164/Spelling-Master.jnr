/**
 * Spelling Master — Menu Screen Controller
 */

const Menu = {
    /**
     * Update all details on the main menu dashboard
     */
    async updateDashboard(player, stats) {
        // Update badge
        const menuPlayerName = document.getElementById('menu-player-name');
        const menuRankIcon = document.getElementById('menu-rank-icon');
        const menuScore = document.getElementById('menu-score');

        if (menuPlayerName) menuPlayerName.innerText = player.profile.name || "Scholar";
        if (menuRankIcon) menuRankIcon.innerText = player.rank_icon || "🌱";
        if (menuScore) menuScore.innerText = player.score;

        // Update counts
        const journalCount = document.getElementById('journal-count');
        if (journalCount) {
            const count = player.journal.length;
            journalCount.innerText = `${count} word${count === 1 ? '' : 's'} learned`;
        }

        const achievementProgress = document.getElementById('achievement-progress');
        if (achievementProgress) {
            const unlocked = Object.values(player.achievements).filter(a => a.unlocked).length;
            achievementProgress.innerText = `${unlocked} / 10 achievements`;
        }

        // Handle infinite mode status
        const menuInfinite = document.getElementById('menu-infinite');
        const infiniteStatus = document.getElementById('infinite-status');

        if (menuInfinite && infiniteStatus) {
            const isUnlocked = player.infinite_mode && player.infinite_mode.unlocked;

            if (isUnlocked) {
                menuInfinite.classList.remove('disabled');
                infiniteStatus.innerText = `Words done: ${player.infinite_mode.words_done}`;
            } else {
                menuInfinite.classList.add('disabled');
                infiniteStatus.innerText = "Complete campaign to unlock";
            }
        }
    },

    /**
     * Trigger welcome back message UI transitions
     */
    showWelcomeBack(player) {
        const newPlayerSection = document.getElementById('new-player-section');
        const returningPlayerSection = document.getElementById('returning-player-section');
        const wbName = document.getElementById('wb-name');
        const wbRank = document.getElementById('wb-rank');
        const wbRankIcon = document.getElementById('wb-rank-icon');
        const wbScore = document.getElementById('wb-score');
        const wbWords = document.getElementById('wb-words');

        if (!newPlayerSection || !returningPlayerSection) return;

        newPlayerSection.style.display = 'none';
        returningPlayerSection.style.display = 'block';

        if (wbName) wbName.innerText = player.profile.name;
        if (wbRank) wbRank.innerText = player.rank;
        if (wbRankIcon) wbRankIcon.innerText = player.rank_icon;
        if (wbScore) wbScore.innerText = player.score;
        if (wbWords) wbWords.innerText = player.journal.length;
    }
};
