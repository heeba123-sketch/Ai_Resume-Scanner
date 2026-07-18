document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('scanner-form');
    const resultsContainer = document.getElementById('results-container');
    const loadingContainer = document.getElementById('loading-container');
    
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // UI updates
        form.closest('section').classList.add('opacity-50', 'pointer-events-none');
        resultsContainer.classList.add('hidden');
        loadingContainer.classList.remove('hidden');
        loadingContainer.style.display = 'flex';
        
        const formData = new FormData(form);
        
        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (response.ok) {
                // Display results
                document.getElementById('match-score').innerText = `${data.match_score}%`;
                document.getElementById('evaluation-text').innerText = data.evaluation || "No evaluation provided.";
                
                const strengthsList = document.getElementById('strengths-list');
                strengthsList.innerHTML = '';
                if (data.strengths && data.strengths.length > 0) {
                    data.strengths.forEach(strength => {
                        const li = document.createElement('li');
                        li.innerText = strength;
                        strengthsList.appendChild(li);
                    });
                } else {
                    strengthsList.innerHTML = '<li class="text-gray-400 italic">None identified.</li>';
                }
                
                const weaknessesList = document.getElementById('weaknesses-list');
                weaknessesList.innerHTML = '';
                if (data.weaknesses && data.weaknesses.length > 0) {
                    data.weaknesses.forEach(weakness => {
                        const li = document.createElement('li');
                        li.innerText = weakness;
                        weaknessesList.appendChild(li);
                    });
                } else {
                    weaknessesList.innerHTML = '<li class="text-gray-400 italic">None identified.</li>';
                }

                const adviceList = document.getElementById('advice-list');
                adviceList.innerHTML = '';
                if (data.advice && data.advice.length > 0) {
                    data.advice.forEach(adv => {
                        const li = document.createElement('li');
                        li.innerText = adv;
                        adviceList.appendChild(li);
                    });
                } else {
                    adviceList.innerHTML = '<li class="text-gray-400 italic">No specific advice generated.</li>';
                }
                
                loadingContainer.classList.add('hidden');
                loadingContainer.style.display = '';
                resultsContainer.classList.remove('hidden');
            } else {
                throw new Error(data.error || 'An error occurred during analysis');
            }
        } catch (error) {
            alert(`Error: ${error.message}`);
            loadingContainer.classList.add('hidden');
            loadingContainer.style.display = '';
        } finally {
            form.closest('section').classList.remove('opacity-50', 'pointer-events-none');
        }
    });
});
