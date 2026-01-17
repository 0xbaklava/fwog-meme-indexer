document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    const memeGrid = document.getElementById('meme-grid');
    const uploadForm = document.getElementById('upload-form');
    let allMemes = [];

    // Toast notification function
    function showToast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        document.body.appendChild(toast);

        setTimeout(() => {
            toast.style.animation = 'slideIn 0.3s ease-out reverse';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }

    // Fetch and load memes
    function loadMemes() {
        fetch('/memes')
            .then(response => response.json())
            .then(memes => {
                allMemes = memes;
                renderMemes(memes);
                loadStats();
            })
            .catch(error => {
                console.error('Error fetching memes:', error);
                showToast('Error loading memes', 'error');
            });
    }

    // Load statistics
    function loadStats() {
        fetch('/stats')
            .then(response => response.json())
            .then(stats => {
                const statsContainer = document.getElementById('stats-container');
                if (statsContainer) {
                    statsContainer.querySelector('.stat-value.total').textContent = stats.total_memes;
                    statsContainer.querySelector('.stat-value.tags').textContent = stats.total_tags;
                }
            })
            .catch(error => console.error('Error fetching stats:', error));
    }

    // Initial load
    loadMemes();

    // Search functionality
    searchInput.addEventListener('input', () => {
        const searchTerm = searchInput.value.toLowerCase();
        const filteredMemes = allMemes.filter(meme =>
            meme.tags.some(tag => tag.toLowerCase().includes(searchTerm)) ||
            meme.filename.toLowerCase().includes(searchTerm) ||
            meme.description.toLowerCase().includes(searchTerm)
        );
        renderMemes(filteredMemes);
    });

    // Handle form submission with AJAX
    if (uploadForm) {
        uploadForm.addEventListener('submit', (e) => {
            e.preventDefault();

            const formData = new FormData(uploadForm);

            fetch('/upload', {
                method: 'POST',
                body: formData,
                headers: {
                    'Accept': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showToast('Meme uploaded successfully!', 'success');
                    uploadForm.reset();
                    loadMemes(); // Reload memes
                } else {
                    showToast(data.error || 'Upload failed', 'error');
                }
            })
            .catch(error => {
                console.error('Error uploading meme:', error);
                showToast('Upload failed', 'error');
            });
        });
    }

    function renderMemes(memesToRender) {
        memeGrid.innerHTML = '';
        if (memesToRender.length === 0) {
            memeGrid.innerHTML = '<p style="grid-column: 1/-1; text-align: center; color: #666;">No memes found</p>';
            return;
        }

        memesToRender.forEach(meme => {
            const memeCard = document.createElement('div');
            memeCard.classList.add('meme-card');

            memeCard.innerHTML = `
                <img src="/static/${meme.path}" alt="${meme.filename}">
                <div class="meme-details">
                    <div class="meme-tags">
                        ${meme.tags.map(tag => `<span class="meme-tag">${tag}</span>`).join('')}
                    </div>
                </div>
            `;

            memeGrid.appendChild(memeCard);
        });
    }
});