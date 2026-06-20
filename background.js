// background.js

// 1. Open the sidebar when the extension icon is clicked
chrome.action.onClicked.addListener((tab) => {
  chrome.sidePanel.open({ tabId: tab.id });
});

// 2. Route text from the content script straight to the side panel
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "ANALYZE_NOTE") {
    // Forward the text to the side panel
    chrome.runtime.sendMessage({
      action: "UPDATE_SUGGESTIONS",
      text: request.text
    }).catch(err => {
      // This catch prevents crashes if the sidepanel isn't open yet
      console.log("Side panel is not open. Ignoring note text.");
    });
  }
});