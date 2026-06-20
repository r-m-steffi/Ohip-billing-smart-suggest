// extension/sidepanel.js

// Listen for messages forwarded from background.js
chrome.runtime.onMessage.addListener((request) => {
  if (request.action === "UPDATE_SUGGESTIONS") {
    // Show spinner immediately when a new typing update drops in
    updateStatus("Analyzing clinical text...", true);
    fetchLiveSuggestions(request.text);
  }
});

function updateStatus(text, showSpinner = false) {
  document.getElementById('status-text').innerText = text;
  document.getElementById('loading-spinner').style.display = showSpinner ? 'block' : 'none';
}

const CODE_DESCRIPTIONS = {
  "A001": { title: "Minor Assessment", explanation: "Triggered by quick assessments, prescription renewals, or minor single-issue tracking." },
  "A007": { title: "Intermediate Assessment", explanation: "Triggered by standard office visits tracking vitals, routine exams, or multi-issue chronic care." },
  "K013": { title: "Counselling - Individual Care", explanation: "Triggered by mental health discussions, psychotherapy sessions, or dedicated active counselling." }
};

async function fetchLiveSuggestions(text) {
  const container = document.getElementById('suggestions-container');
  const lowercaseNote = text.toLowerCase();
  const matchedCodes = [];

  // Keywords Matching Engine
  if (lowercaseNote.includes('anxiety') || lowercaseNote.includes('counsel') || lowercaseNote.includes('depress') || lowercaseNote.includes('panic')) {
    matchedCodes.push("K013");
  }
  if (lowercaseNote.includes('vitals') || lowercaseNote.includes('bp') || lowercaseNote.includes('prescription') || lowercaseNote.includes('hypertension')) {
    matchedCodes.push("A007");
  }
  if (lowercaseNote.includes('cough') || lowercaseNote.includes('renewal') || lowercaseNote.includes('suture')) {
    matchedCodes.push("A001");
  }

  if (matchedCodes.length === 0) {
    container.innerHTML = `<p style="color:#6c757d; font-size:0.9em;">Analyzing text... No medical keyword matches found yet.</p>`;
    updateStatus("Analysis complete (No matches)", false);
    return;
  }

  container.innerHTML = ''; // Reset container layout

  for (const code of matchedCodes) {
    try {
      updateStatus(`Querying Python database for fee code: ${code}...`, true);
      
      const response = await fetch(`http://127.0.0.1:8000/get_fee?code=${code}`);
      if (!response.ok) throw new Error(`API returned HTTP Error ${response.status}`);
      
      const dbData = await response.json();
      const trueFee = `$${dbData.provider_fee.toFixed(2)}`;
      const metadata = CODE_DESCRIPTIONS[code];

      const card = document.createElement('div');
      card.className = 'card';
      card.innerHTML = `
        <div class="code-header">
          <span class="code-badge">${code}</span>
          <span class="fee">${trueFee}</span>
        </div>
        <strong>${metadata.title}</strong>
        <div class="explanation">💡 ${metadata.explanation}</div>
        <button class="btn-apply" data-code="${code}">Inject ${code} Into Form</button>
      `;

      card.querySelector('.btn-apply').addEventListener('click', () => {
        chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
          if (tabs[0]?.id) {
            chrome.tabs.sendMessage(tabs[0].id, { action: "INJECT_CODE", code: `${code}` });
          }
        });
      });

      container.appendChild(card);
    } catch (err) {
      console.error(err);
      container.innerHTML += `<div style="color:#dc3545; padding:8px; font-size:0.85em;">⚠️ Error loading ${code}: Backend server offline or code entry invalid.</div>`;
    }
  }
  
  updateStatus("Suggestions up-to-date", false);
}