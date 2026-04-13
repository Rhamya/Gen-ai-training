function setExample(text) {
    document.getElementById('query').value = text;
}

document.getElementById('processBtn').addEventListener('click', async () => {
    const queryText = document.getElementById('query').value.trim();
    if (!queryText) return;

    const btn = document.getElementById('processBtn');
    const spinner = document.getElementById('spinner');
    const btnText = btn.querySelector('span');
    const resultSection = document.getElementById('resultSection');

    // UI Loading state
    btn.disabled = true;
    spinner.style.display = 'block';
    btnText.style.opacity = '0';
    resultSection.classList.add('hidden');

    try {
        const response = await fetch('/api/process', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: queryText })
        });
        
        if (!response.ok) throw new Error('Network response was not ok');
        
        const data = await response.json();
        
        // Update UI with response
        updateUI(data);

    } catch (error) {
        console.error('Error processing query:', error);
        alert("Failed to process the query. Ensure the backend server is running.");
    } finally {
        // Reset UI Loading state
        btn.disabled = false;
        spinner.style.display = 'none';
        btnText.style.opacity = '1';
    }
});

function updateUI(data) {
    const { sentiment, path, response } = data;
    
    const resultSection = document.getElementById('resultSection');
    const sentimentBadge = document.getElementById('sentimentBadge');
    const dynamicNode = document.getElementById('dynamicNode');
    const responseText = document.getElementById('responseText');
    const pathTaken = document.getElementById('pathTaken');
    const responseCard = document.querySelector('.response-card');

    // Reset classes
    sentimentBadge.className = 'badge';
    dynamicNode.className = 'node active-branch';
    responseCard.className = 'response-card';

    // Apply specific sentiment styles
    if (sentiment === 'positive') {
        sentimentBadge.textContent = 'Positive 😁';
        sentimentBadge.classList.add('positive');
        dynamicNode.classList.add('positive');
        responseCard.classList.add('positive');
        dynamicNode.textContent = 'appreciation_handler';
    } else if (sentiment === 'negative') {
        sentimentBadge.textContent = 'Negative 🚨';
        sentimentBadge.classList.add('negative');
        dynamicNode.classList.add('negative');
        responseCard.classList.add('negative');
        dynamicNode.textContent = 'support_handler';
    } else {
        sentimentBadge.textContent = 'Neutral 😐';
        sentimentBadge.classList.add('neutral');
        dynamicNode.classList.add('neutral');
        responseCard.classList.add('neutral');
        dynamicNode.textContent = 'general_response_handler';
    }

    // Set Text Content
    responseText.textContent = response;
    pathTaken.textContent = path;

    // Show results
    resultSection.classList.remove('hidden');
}
