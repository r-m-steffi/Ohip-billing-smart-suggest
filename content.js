// extension/content.js
let typingTimer;
const DEBOUNCE_DELAY = 1200; 

function scanAndSend(e) {
  // Grab the text from the element where the user is actively typing
  const target = e.target;
  const noteText = target.value || target.innerText || "";
  
  // Debug tracker: Prints exactly what you typed to the webpage console log
  console.log("OHIP Scanner captured text length:", noteText.trim().length);
  
  if (noteText.trim().length > 2) {
    chrome.runtime.sendMessage({
      action: "ANALYZE_NOTE",
      text: noteText
    }).catch(err => console.log("Side panel window closed. Ignoring text."));
  }
}

// Fixed Global Event Listener: Catches typing instantly on any webpage input node
document.addEventListener('input', (event) => {
  clearTimeout(typingTimer);
  typingTimer = setTimeout(() => scanAndSend(event), DEBOUNCE_DELAY);
});

// Listener to inject a chosen billing code straight back into the active focus text box
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "INJECT_CODE") {
    const billingInput = document.activeElement;
    
    if (billingInput) {
      // 1. Grab the current text/description already typed by the physician
      const currentNote = billingInput.value || billingInput.innerText || "";
      
      // 2. Format how the code will look at the bottom of the note
      const injectionText = `\n\n[OHIP Billing Code: ${request.code}]`;
      
      // 3. Combine them together so the original description is completely preserved
      if (billingInput.tagName === 'TEXTAREA' || billingInput.tagName === 'INPUT') {
        billingInput.value = currentNote + injectionText;
      } else if (billingInput.isContentEditable) {
        billingInput.innerText = currentNote + injectionText;
      }
      
      // Trigger an input event so the webpage recognizes the changes
      billingInput.dispatchEvent(new Event('input', { bubbles: true }));
      sendResponse({ success: true });
    }
  }
});