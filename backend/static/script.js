document.addEventListener('DOMContentLoaded', function() {
    const generateMapBtn = document.getElementById('generateMap');
    const generateQuestBtn = document.getElementById('generateQuest');
    const generateAssetBtn = document.getElementById('generateAsset');

    const mapOutput = document.getElementById('mapOutput');
    const questOutput = document.getElementById('questOutput');
    const assetOutput = document.getElementById('assetOutput');
    
    // Create error display element if it doesn't exist
    let errorDiv = document.getElementById('error');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.id = 'error';
        errorDiv.className = 'error-message hidden';
        document.body.appendChild(errorDiv);
    }
    
    let errorMessage = document.getElementById('errorMessage');
    if (!errorMessage) {
        errorMessage = document.createElement('p');
        errorMessage.id = 'errorMessage';
        errorDiv.appendChild(errorMessage);
    }

    const themeButtons = document.querySelectorAll('.theme-btn');
    const complexityButtons = document.querySelectorAll('.complexity-btn');

    // **CRITICAL FIX:** Correctly set API_BASE_URL to include /api path
    const API_BASE_URL = 'http://127.0.0.1:5000/api';

    // Set initial state
    let currentTheme = 'fantasy';
    let currentSize = 'medium';

    // Event listeners for the generate buttons
    generateMapBtn.addEventListener('click', () => generateMap());
    generateQuestBtn.addEventListener('click', () => generateContent('quest'));
    generateAssetBtn.addEventListener('click', () => generateContent('asset'));

    // Theme selector functionality
    themeButtons.forEach(button => {
        button.addEventListener('click', function() {
            themeButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');
            currentTheme = this.getAttribute('data-theme');
        });
    });

    // Complexity selector functionality
    complexityButtons.forEach(button => {
        button.addEventListener('click', function() {
            complexityButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');
            currentSize = this.getAttribute('data-size');
        });
    });

    // Map generation function
    async function generateMap() {
        // Hide previous errors
        hideError();
        
        // Show loading state
        setLoadingState(generateMapBtn, true);
        
        try {
            // **HARD-CODED FETCH FIX FOR ROBUSTNESS**
            const response = await fetch(`${API_BASE_URL}/generate-map`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    theme: currentTheme, 
                    size: currentSize 
                })
            });

            // Check if response is JSON
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                const data = await response.json();
                
                if (data.status === 'success') {
                    // Process the JSON data
                    displayMap(data.map);
                } else {
                    throw new Error(data.error || 'Unknown error occurred');
                }
            } else {
                throw new TypeError("Server returned HTML instead of JSON");
            }
        } catch (error) {
            console.error('Error:', error);
            showError('Failed to generate map. Please check the console for details. ' + error.message);
            
            // Fallback to client-side generation
            generateMapFallback();
        } finally {
            setLoadingState(generateMapBtn, false);
        }
    }

    // Function to display the map
    function displayMap(mapData) {
        const mapContainer = document.getElementById('mapContainer');
        if (!mapContainer) {
            console.error('Map container not found');
            return;
        }
        
        mapContainer.innerHTML = '';
        
        const terrainNames = {
            'grass': 'Grass',
            'water': 'Water',
            'mountain': 'Mountain',
            'forest': 'Forest',
            'town': 'Town'
        };
        
        mapData.forEach(terrain => {
            const cell = document.createElement('div');
            cell.className = `map-cell ${terrain}`;
            cell.textContent = terrainNames[terrain].charAt(0);
            cell.title = terrainNames[terrain];
            mapContainer.appendChild(cell);
        });
    }

    // Fallback map generation
    function generateMapFallback() {
        const mapContainer = document.getElementById('mapContainer');
        if (!mapContainer) return;
        
        mapContainer.innerHTML = '';
        
        const terrains = ['grass', 'water', 'mountain', 'forest', 'town'];
        const terrainNames = {
            'grass': 'Grass',
            'water': 'Water', 
            'mountain': 'Mountain',
            'forest': 'Forest',
            'town': 'Town'
        };
        
        // Adjust grid size based on complexity
        const gridSizes = {'small': 16, 'medium': 25, 'large': 36};
        const numCells = gridSizes[currentSize] || 25;
        
        for (let i = 0; i < numCells; i++) {
            const randomIndex = Math.floor(Math.random() * terrains.length);
            const terrain = terrains[randomIndex];
            
            const cell = document.createElement('div');
            cell.className = `map-cell ${terrain}`;
            cell.textContent = terrainNames[terrain].charAt(0);
            cell.title = terrainNames[terrain];
            mapContainer.appendChild(cell);
        }
    }

    // Quest and asset generation
    async function generateContent(type) {
        // Hide previous errors
        hideError();
        
        // Show loading state
        const button = type === 'quest' ? generateQuestBtn : generateAssetBtn;
        setLoadingState(button, true);
        
        try {
            // **HARD-CODED FETCH FIX FOR ROBUSTNESS**
            const response = await fetch(`${API_BASE_URL}/generate-${type}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    theme: currentTheme, 
                    size: currentSize 
                })
            });

            if (!response.ok) {
                throw new Error(`Server returned ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();

            // Display results based on type
            if (type === 'quest') {
                displayQuest(data);
            } else if (type === 'asset') {
                displayAsset(data);
            }
        } catch (error) {
            console.error('Error:', error);
            showError(`Failed to generate ${type}. Please check the console for details. ` + error.message);
            
            // Fallback to client-side generation
            if (type === 'quest') {
                generateQuestFallback();
            } else {
                generateAssetFallback();
            }
        } finally {
            setLoadingState(button, false);
        }
    }

    // Display quest function
    function displayQuest(data) {
        questOutput.innerHTML = `
            <div class="quest-item">
                <h3>${data.title || 'Generated Quest'}</h3>
                <p><strong>Objective:</strong> ${data.objective || 'Complete the task'}</p>
                <p><strong>Location:</strong> ${data.location || 'Unknown location'}</p>
                <p><strong>Reward:</strong> ${data.reward || 'Experience points'}</p>
                <p><strong>Difficulty:</strong> ${data.difficulty || 'Medium'}</p>
            </div>
            <p>${data.description || 'A procedurally generated quest.'}</p>
        `;
    }

    // Display asset function
    function displayAsset(data) {
        // Icons for different asset types
        const icons = {
            'Sword': '⚔️', 'Shield': '🛡️', 'Potion': '🧪', 'Amulet': '🔮', 
            'Staff': '🪄', 'Bow': '🏹', 'Armor': '🥋', 'Blaster': '🔫',
            'Implant': '🔌', 'Device': '📟', 'Tool': '🛠️', 'Grenade': '💣', 'Drone': '🚁'
        };
        
        const icon = icons[data.type] || '📦';
        
        assetOutput.innerHTML = `
            <div class="asset-item">
                <div class="asset-icon">
                    ${icon}
                </div>
                <div>
                    <h3>${data.name || 'Unknown Asset'}</h3>
                    <p><strong>Type:</strong> ${data.type || 'Miscellaneous'}</p>
                    <p><strong>Value:</strong> ${data.value || '100'} gold</p>
                    <p><strong>Properties:</strong> +${data.bonus || '10'} ${data.property || 'Power'}</p>
                    <p><strong>Rarity:</strong> ${data.rarity || 'Common'}</p>
                </div>
            </div>
            <p>This procedurally generated asset is unique and fits within the ${data.theme || 'fantasy'} theme.</p>
        `;
    }

    // Fallback quest generation
    function generateQuestFallback() {
        const questTypes = ['Retrieve', 'Defeat', 'Explore', 'Escort', 'Deliver'];
        const locations = ['Dark Forest', 'Dragon Mountain', 'Ancient Ruins', 'Enchanted Lake', 'Haunted Castle'];
        const objectives = ['artifact', 'spellbook', 'dragon egg', 'magic crystal', 'ancient relic'];
        const rewards = ['500 gold', 'rare weapon', 'magic potion', 'enchanted armor', 'unique spell'];
        
        const randomQuest = questTypes[Math.floor(Math.random() * questTypes.length)];
        const randomLocation = locations[Math.floor(Math.random() * locations.length)];
        const randomObjective = objectives[Math.floor(Math.random() * objectives.length)];
        const randomReward = rewards[Math.floor(Math.random() * rewards.length)];
        
        questOutput.innerHTML = `
            <div class="quest-item">
                <h3>${randomQuest} Quest</h3>
                <p><strong>Location:</strong> ${randomLocation}</p>
                <p><strong>Objective:</strong> ${randomQuest.toLowerCase()} the ${randomObjective}</p>
                <p><strong>Reward:</strong> ${randomReward}</p>
                <p><strong>Difficulty:</strong> ${currentSize}</p>
            </div>
            <p>Generated quest details with unique objectives and rewards. The quest is balanced for ${currentSize} difficulty and fits within the ${currentTheme} theme.</p>
        `;
    }

    // Fallback asset generation
    function generateAssetFallback() {
        const assetTypes = ['Sword', 'Shield', 'Potion', 'Amulet', 'Staff', 'Bow', 'Armor'];
        const prefixes = ['Ancient', 'Enchanted', 'Divine', 'Mystic', 'Cursed', 'Heroic', 'Dragon'];
        const suffixes = ['Power', 'Wisdom', 'Flames', 'Light', 'Shadows', 'Justice', 'Destruction'];
        
        const randomType = assetTypes[Math.floor(Math.random() * assetTypes.length)];
        const randomPrefix = prefixes[Math.floor(Math.random() * prefixes.length)];
        const randomSuffix = suffixes[Math.floor(Math.random() * suffixes.length)];
        
        const assetName = `${randomPrefix} ${randomType} of ${randomSuffix}`;
        const assetValue = Math.floor(Math.random() * 1000) + 500;
        
        // Different icons for different asset types
        const icons = {
            'Sword': '⚔️', 'Shield': '🛡️', 'Potion': '🧪', 'Amulet': '🔮', 
            'Staff': '🪄', 'Bow': '🏹', 'Armor': '🥋'
        };
        
        assetOutput.innerHTML = `
            <div class="asset-item">
                <div class="asset-icon">
                    ${icons[randomType] || '📦'}
                </div>
                <div>
                    <h3>${assetName}</h3>
                    <p><strong>Type:</strong> ${randomType}</p>
                    <p><strong>Value:</strong> ${assetValue} gold</p>
                    <p><strong>Properties:</strong> +${Math.floor(Math.random() * 10) + 5} ${['Strength', 'Intelligence', 'Agility', 'Defense'][Math.floor(Math.random() * 4)]}</p>
                    <p><strong>Rarity:</strong> ${currentSize}</p>
                </div>
            </div>
            <p>This procedurally generated asset is unique and balanced for ${currentSize}-level characters. It fits perfectly within the ${currentTheme} theme of your game world.</p>
        `;
    }

    // Helper functions
    function setLoadingState(button, isLoading) {
        if (isLoading) {
            button.disabled = true;
            button.textContent = 'GENERATING...';
            button.classList.add('loading');
        } else {
            button.disabled = false;
            button.textContent = button.id === 'generateMap' ? 'GENERATE MAP' : 
                               button.id === 'generateQuest' ? 'GENERATE QUEST' : 'GENERATE ASSET';
            button.classList.remove('loading');
        }
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorDiv.classList.remove('hidden');
        errorDiv.classList.add('error-message');
    }

    function hideError() {
        errorDiv.classList.add('hidden');
    }

    // Generate initial content on page load
    setTimeout(() => {
        generateMapFallback();
        generateQuestFallback();
        generateAssetFallback();
    }, 500);
});