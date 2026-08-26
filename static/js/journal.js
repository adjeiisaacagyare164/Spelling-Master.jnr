/**
 * Spelling Master — Vocabulary Journal Screen Controller
 */

const Journal = {
    init() {
        this.searchInput = document.getElementById('journal-search');
        this.categoryFilter = document.getElementById('journal-category-filter');
        this.sortSelect = document.getElementById('journal-sort');

        if (this.searchInput) {
            this.searchInput.addEventListener('input', () => this.refreshList());
        }
        if (this.categoryFilter) {
            this.categoryFilter.addEventListener('change', () => this.refreshList());
        }
        if (this.sortSelect) {
            this.sortSelect.addEventListener('change', () => this.refreshList());
        }
    },

    /**
     * Fetch filter options and populate selector
     */
    async populateCategories() {
        if (!this.categoryFilter) return;

        try {
            const data = await API.getLevels(); // contains categories list indirectly
            const categories = [
                "Daily Life", "Food", "Animals", "Nature",
                "Education", "Geography", "Sports",
                "Science", "Technology", "Environment",
                "Leadership", "Communication", "Business",
                "History"
            ];

            // Re-render select options
            this.categoryFilter.innerHTML = '<option value="">All Categories</option>';
            categories.forEach(cat => {
                const opt = document.createElement('option');
                opt.value = cat;
                opt.innerText = cat;
                this.categoryFilter.appendChild(opt);
            });
        } catch (e) {
            console.error(e);
        }
    },

    /**
     * Pull journal data from API and render list items
     */
    async refreshList() {
        const listContainer = document.getElementById('journal-list');
        const emptyState = document.getElementById('journal-empty');
        const totalText = document.getElementById('journal-total');

        if (!listContainer) return;

        const search = this.searchInput ? this.searchInput.value : '';
        const cat = this.categoryFilter ? this.categoryFilter.value : '';
        const sort = this.sortSelect ? this.sortSelect.value : 'date';

        try {
            const data = await API.getJournal(cat, search, sort);

            if (totalText) {
                totalText.innerText = `${data.total} word${data.total === 1 ? '' : 's'}`;
            }

            // Clear previous items
            const oldItems = listContainer.querySelectorAll('.journal-item');
            oldItems.forEach(item => item.remove());

            if (data.journal.length === 0) {
                if (emptyState) emptyState.style.display = 'block';
                return;
            }

            if (emptyState) emptyState.style.display = 'none';

            data.journal.forEach(entry => {
                const item = document.createElement('div');
                item.classList.add('journal-item');

                // Difficulty Stars
                let stars = '';
                for (let i = 0; i < entry.difficulty; i++) {
                    stars += '⭐';
                }

                item.innerHTML = `
                    <div class="journal-item-header">
                        <span class="journal-item-word accent">${entry.word}</span>
                        <div class="journal-item-meta">
                            <span class="journal-item-category">${entry.category}</span>
                            <span class="journal-item-correct">Mastered x${entry.correct_count || 1}</span>
                        </div>
                    </div>
                    <p class="journal-item-def"><strong>${entry.part_of_speech ? '(' + entry.part_of_speech + ') ' : ''}</strong>${entry.definition}</p>
                    ${entry.example ? `<p class="journal-item-example">"${entry.example}"</p>` : ''}
                `;
                listContainer.appendChild(item);
            });
        } catch (error) {
            console.error("Journal refresh failed:", error);
        }
    }
};
