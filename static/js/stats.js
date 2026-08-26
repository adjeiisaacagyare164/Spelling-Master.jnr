/**
 * Spelling Master — Statistics Screen Controller
 */

const Stats = {
    /**
     * Render all performance and metric cards
     */
    async refreshDashboard() {
        try {
            const data = await API.getStats();

            // Rank header updates
            const rankName = document.getElementById('stats-rank-name');
            const rankIcon = document.getElementById('stats-rank-icon');
            const totalScore = document.getElementById('stats-total-score');

            if (rankName) rankName.innerText = data.rank;
            if (rankIcon) rankIcon.innerText = data.rank_icon;
            if (totalScore) totalScore.innerText = data.total_score;

            // Next Rank progress update
            const nextSection = document.getElementById('next-rank-section');
            const nextLabel = document.getElementById('next-rank-label');
            const nextFill = document.getElementById('next-rank-fill');

            if (data.next_rank && nextSection) {
                nextSection.style.display = 'flex';
                if (nextLabel) nextLabel.innerText = `Next Rank: ${data.next_rank.icon} ${data.next_rank.name}`;

                // Average percentage of the four requirements
                const p = data.next_rank.progress;
                const avgPct = Math.round(
                    (p.words.percent + p.score.percent + p.level.percent + p.achievements.percent) / 4
                );
                if (nextFill) nextFill.style.width = `${avgPct}%`;
            } else if (nextSection) {
                // Maximum rank reached
                nextSection.style.display = 'none';
            }

            // Stat Cards Grid
            const grid = document.getElementById('stats-grid');
            if (grid) {
                const accuracy = data.total_correct + data.total_incorrect > 0
                    ? Math.round((data.total_correct / (data.total_correct + data.total_incorrect)) * 100)
                    : 0;

                const items = [
                    { icon: "📚", val: data.total_words_learned, label: "Words Learned" },
                    { icon: "🎯", val: `${accuracy}%`, label: "Spelling Accuracy" },
                    { icon: "🔥", val: data.highest_streak, label: "Highest Streak" },
                    { icon: "⚔️", val: `${data.campaign_levels_completed} / 5`, label: "Campaign Progress" },
                    { icon: "♾️", val: data.infinite_words, label: "Infinite Words Completed" },
                    { icon: "📅", val: data.daily_challenges_completed, label: "Daily Challenges" },
                    { icon: "🧠", val: data.no_hint_correct, label: "Perfect Spelling (No Hints)" },
                    { icon: "⏭️", val: data.total_skipped, label: "Words Skipped" },
                    { icon: "💾", val: data.vocab_db_size, label: "Total Vocabulary Pool" }
                ];

                grid.innerHTML = '';
                items.forEach(item => {
                    const card = document.createElement('div');
                    card.classList.add('glass-card', 'stat-card');
                    card.style.maxWidth = '100%';
                    card.style.padding = '1.5rem';

                    card.innerHTML = `
                        <span class="stat-icon">${item.icon}</span>
                        <span class="stat-value">${item.val}</span>
                        <span class="stat-label">${item.label}</span>
                    `;
                    grid.appendChild(card);
                });
            }
        } catch (e) {
            console.error("Failed to load statistics dashboard:", e);
        }
    }
};
