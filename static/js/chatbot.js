/**
 * Chatbot Module
 * Handles chat interactions, message display, and communication with backend
 */

// Chatbot State
let chatHistory = [];
let isWaitingForResponse = false;

function isMusicControlMessage(text) {
  if (!text) return false;
  const msg = text.toLowerCase().trim();

  const emotions = ["happy", "sad", "angry", "neutral"];
  const hasEmotion = emotions.some(m => msg.includes(m));

  if (msg.includes("play") && hasEmotion) {
    return true;
  }

  if (msg.includes("pause") || msg.includes("stop")) return true;
  if (msg.includes("resume")) return true;
  if (msg.includes("next") || msg.includes("skip")) return true;
  if (msg.includes("previous") || msg.includes("back")) return true;
  if (msg.includes("shuffle")) return true;
  if (msg.includes("volume up") || msg.includes("louder")) return true;
  if (msg.includes("volume down") || msg.includes("quieter")) return true;

  if (msg === "play" || msg.startsWith("play ")) return true;

  return false;
}

async function handleMusicIntent(text) {
  const msg = text.toLowerCase().trim();

  if (msg.includes("pause") || msg.includes("stop")) return await fetch("/player/pause").then(() => "⏸ Paused.");
  if (msg.includes("resume") || (msg.includes("play") && !msg.includes("playlist"))) 
    return await fetch("/player/resume").then(() => "▶ Playing.");
  if (msg.includes("next") || msg.includes("skip")) return await fetch("/player/next").then(() => "⏭ Next track.");
  if (msg.includes("previous") || msg.includes("back"))
    return await fetch("/player/previous").then(() => "⏮ Previous track.");

  if (msg.includes("shuffle"))
    return await fetch("/player/shuffle").then(() => "🔀 Shuffle toggled.");

  if (msg.includes("volume up") || msg.includes("louder"))
    return await fetch("/player/volume?level=+10").then(() => "🔊 Volume increased.");

  if (msg.includes("volume down") || msg.includes("quieter"))
    return await fetch("/player/volume?level=-10").then(() => "🔉 Volume decreased.");

  const emotions = ["happy", "sad", "angry", "neutral"];
  const mood = emotions.find(m => msg.includes(m));
  if (mood) {
    window.location.href = `/playlist/${mood}?auto=1`;
    return `🎧 Starting your ${mood} playlist...`;
  }

  return "🤖 I didn't understand — you can say: play, pause, next, shuffle, volume up, play happy playlist.";
}

// Get DOM elements (lazy - called when needed)
function getDOMElements() {
  return {
    chatbotBubble: document.getElementById('chatbotBubble'),
    chatPanel: document.getElementById('chatPanel'),
    chatMessages: document.getElementById('chatMessages'),
    chatInput: document.getElementById('chatInput'),
    sendChatBtn: document.getElementById('sendChatBtn'),
    closeChatBtn: document.getElementById('closeChatBtn')
  };
}

/**
 * Initialize chatbot event listeners
 */
function initChatbot() {
  const el = getDOMElements();
  
  console.log('🤖 Initializing chatbot...');
  console.log('chatbotBubble:', el.chatbotBubble);
  console.log('chatPanel:', el.chatPanel);
  
  if (!el.chatbotBubble || !el.chatPanel) {
    console.error('❌ Chatbot elements not found in DOM');
    return;
  }
  
  el.chatbotBubble.addEventListener('click', openChat);
  el.closeChatBtn?.addEventListener('click', closeChat);
  el.sendChatBtn?.addEventListener('click', sendMessage);

  el.chatInput?.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });
  
  console.log('✅ Chatbot initialized');
}

/**
 * Open the chat panel with smooth animation
 */
function openChat() {
  const el = getDOMElements();
  console.log('🔓 Opening chat panel...');
  console.log('chatPanel classes before:', el.chatPanel?.className);
  
  el.chatPanel?.classList.add('open');
  
  console.log('chatPanel classes after:', el.chatPanel?.className);
  if (el.chatbotBubble) el.chatbotBubble.style.scale = '0.9';

  setTimeout(() => {
    el.chatInput?.focus();
    if (el.chatbotBubble) el.chatbotBubble.style.scale = '1';
    console.log('✅ Chat panel opened');
  }, 150);
}

/**
 * Close the chat panel with smooth animation
 */
function closeChat() {
  const el = getDOMElements();
  console.log('🔒 Closing chat panel...');
  el.chatPanel?.classList.remove('open');
}

/**
 * Add a message to the chat display
 * @param {string} text - The message text
 * @param {string} sender - 'user' or 'bot'
 */
function addMessageToChat(text, sender = 'bot') {
  const el = getDOMElements();
  if (!el.chatMessages) return;

  const messageDiv = document.createElement('div');
  messageDiv.className = `chat-message ${sender}`;

  const bubbleDiv = document.createElement('div');
  bubbleDiv.className = 'message-bubble';
  bubbleDiv.textContent = text;

  messageDiv.appendChild(bubbleDiv);
  el.chatMessages.appendChild(messageDiv);

  // Auto-scroll to bottom
  setTimeout(() => {
    el.chatMessages.scrollTop = el.chatMessages.scrollHeight;
  }, 80);
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
  const el = getDOMElements();
  if (!el.chatMessages) return;

  const typingDiv = document.createElement('div');
  typingDiv.className = 'chat-message bot';
  typingDiv.id = 'typingIndicator';

  const bubbleDiv = document.createElement('div');
  bubbleDiv.className = 'typing-indicator';

  for (let i = 0; i < 3; i++) {
    const dot = document.createElement('span');
    bubbleDiv.appendChild(dot);
  }

  typingDiv.appendChild(bubbleDiv);
  el.chatMessages.appendChild(typingDiv);

  setTimeout(() => {
    el.chatMessages.scrollTop = el.chatMessages.scrollHeight;
  }, 80);
}

/**
 * Remove typing indicator
 */
function removeTypingIndicator() {
  const indicator = document.getElementById('typingIndicator');
  indicator?.remove();
}

/**
 * Get current emotion from the emotion detection UI
 * @returns {string|null} The current emotion or null if not detected
 */
function getCurrentEmotion() {
  const emotionText = document.getElementById('emotionText');
  if (emotionText?.textContent && emotionText.textContent !== 'Emotion') {
    return emotionText.textContent.toLowerCase();
  }
  return null;
}

/**
 * Get current playlist info from the UI
 * @returns {object} Playlist info or empty object
 */
function getCurrentPlaylistInfo() {
  const playlistName = document.getElementById('currentMoodPlaylist');
  if (playlistName?.textContent) {
    return {
      playlist_name: playlistName.textContent
    };
  }
  return {};
}

/**
 * Send a message and get chatbot response
 */
async function sendMessage() {
  const el = getDOMElements();
  const userMessage = el.chatInput?.value.trim();
  
  if (!userMessage || isWaitingForResponse) {
    return;
  }

  // Clear input
  el.chatInput.value = '';

  // Add user message to chat
  addMessageToChat(userMessage, 'user');
  chatHistory.push({ role: 'user', content: userMessage });

  // Show typing indicator
  isWaitingForResponse = true;
  showTypingIndicator();

  try {
    if (isMusicControlMessage(userMessage)) {
      const botMessage = await handleMusicIntent(userMessage);

      removeTypingIndicator();
      addMessageToChat(botMessage, 'bot');
      chatHistory.push({ role: 'bot', content: botMessage });
      return;
    }

    // Prepare context from current UI state
    const emotion = getCurrentEmotion();
    const playlistInfo = getCurrentPlaylistInfo();

    // Send to backend (route is registered at /chat)
    const response = await fetch('/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: userMessage,
        emotion: emotion,
        playlist_info: playlistInfo,
        chat_history: chatHistory
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();

    // Remove typing indicator
    removeTypingIndicator();

    // Add bot response
    const botMessage = data.response || 'Sorry, I had trouble understanding that. Try again?';
    addMessageToChat(botMessage, 'bot');
    chatHistory.push({ role: 'bot', content: botMessage });

  } catch (error) {
    console.error('Chatbot error:', error);
    removeTypingIndicator();
    addMessageToChat('Oops! Something went wrong. Please try again.', 'bot');
  } finally {
    isWaitingForResponse = false;
  }
}

/**
 * Initialize chatbot when DOM is ready
 */
function setupChatbot() {
  // Ensure elements exist, then initialize chatbot
  const el = getDOMElements();
  if (!el.chatbotBubble || !el.chatPanel) {
    console.warn('Chatbot elements not found at initial DOMContentLoaded; will retry on interaction.');
  }
  // Always attempt to initialize; initChatbot itself will bail if elements missing
  initChatbot();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', setupChatbot);
} else {
  setupChatbot();
}
