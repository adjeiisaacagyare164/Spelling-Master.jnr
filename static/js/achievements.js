/**
 * Spelling Master — Achievements Screen Controller
 */

const Achievements = {
    /**
     * Load achievements from backend and render inside cards grid
     */
    async refreshGrid() {
        const grid = document.getElementById('achievements-grid');
        const counter = document.getElementById('achievement-counter');
        const fill = document.getElementById('achievements-progress-fill');

        if (!grid) return;

        try {
            const data = await API.getAchievements();

            if (counter) counter.innerText = `${data.unlocked} / ${data.total}`;
            if (fill) fill.style.width = `${data.percent}%`;

            grid.innerHTML = '';

            data.achievements.forEach(ach => {
                const card = document.createElement('div');
                card.classList.add('achievement-card-item');
                if (ach.unlocked) {
                    card.classList.add('unlocked');
                }

                let dateStr = '';
                if (ach.unlocked && ach.date) {
                    const d = new Date(ach.date);
                    dateStr = `<span class="achievement-card-date">Unlocked ${d.toLocaleDateString()}</span>`;
                } else {
                    dateStr = `<span class="achievement-card-date" style="color: var(--text-muted)">Locked</span>`;
                }

                card.innerHTML = `
                    <div class="achievement-card-icon">${ach.icon}</div>
                    <div class="achievement-card-info">
                        <span class="achievement-card-name">${ach.name}</span>
                        <span class="achievement-card-desc">${ach.description}</span>
                        ${dateStr}
                    </div>
                `;
                grid.appendChild(card);
            });
        } catch (error) {
            console.error("Failed to load achievements grid:", error);
        }
    }
};
