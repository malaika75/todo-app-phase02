'use client';

import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../hooks/useAuth';

const ChatInterface = ({ initialConversationId = null }) => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState(initialConversationId);
  const [showChat, setShowChat] = useState(false);
  const messagesEndRef = useRef(null);
  const { user, token } = useAuth();
  const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  // Scroll to bottom of messages
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  // Load conversation history if conversationId is provided
  useEffect(() => {
    if (conversationId && user) {
      loadConversationHistory(conversationId);
    }
  }, [conversationId, user]);

  const loadConversationHistory = async (convId) => {
    if (!token) {
      console.error('No authentication token available');
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/conversation/${convId}/messages`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        setMessages(data.messages.map(msg => ({
          id: msg.id,
          role: msg.role,
          content: msg.content,
          timestamp: new Date(msg.timestamp),
        })));
      } else {
        // Handle error response similar to sendMessage
        let errorDetail = 'Failed to load conversation history';
        try {
          const contentType = response.headers.get('content-type');
          if (contentType && contentType.includes('application/json')) {
            const errorData = await response.json();
            errorDetail = errorData.detail || errorData.message || 'Unknown error occurred';
          } else {
            const errorText = await response.text();
            errorDetail = `Server error: ${response.status} - ${response.statusText}`;
            console.error('Server response (non-JSON):', errorText);
          }
        } catch (parseError) {
          console.error('Error parsing server response:', parseError);
          errorDetail = `Server error: ${response.status} - ${response.statusText}`;
        }

        console.error('Failed to load conversation history:', errorDetail);
      }
    } catch (error) {
      console.error('Error loading conversation history:', error);
    }
  };

  const sendMessage = async () => {

    if (!inputValue.trim() || isLoading || !user) {
      return;
    }

    if (!token) {
      console.error('No authentication token available');
      return;
    }

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputValue,
      timestamp: new Date(),
    };

    // Add user message to UI immediately
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const requestBody = {
        message: inputValue.trim(),
      };

      if (conversationId) {
        requestBody.conversation_id = conversationId;
      }

      console.log("CHAT TOKEN:", token);

      const response = await fetch(`${API_BASE_URL}/api/chat/`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },

        body: JSON.stringify(requestBody),
      });



      if (response.ok) {
        const data = await response.json();

        // Update conversation ID if it was created
        if (data.conversation_id && !conversationId) {
          setConversationId(data.conversation_id);
        }

        const assistantMessage = {
          id: `assistant-${Date.now()}`,
          role: 'assistant',
          content: data.response,
          timestamp: new Date(),
        };

        setMessages(prev => [...prev, assistantMessage]);
      } else {
        // Try to parse error response as JSON, but handle HTML responses gracefully
        let errorDetail = 'Failed to get response from chatbot';
        try {
          const contentType = response.headers.get('content-type');
          if (contentType && contentType.includes('application/json')) {
            const errorData = await response.json();
            errorDetail = errorData.detail || errorData.message || 'Unknown error occurred';
          } else {
            // If response is not JSON (likely an HTML error page), read as text
            const errorText = await response.text();
            errorDetail = `Server error: ${response.status} - ${response.statusText}`;
            console.error('Server response (non-JSON):', errorText);
          }
        } catch (parseError) {
          console.error('Error parsing server response:', parseError);
          errorDetail = `Server error: ${response.status} - ${response.statusText}`;
        }

        const errorMessage = {
          id: `error-${Date.now()}`,
          role: 'assistant',
          content: `Error: ${errorDetail}`,
          timestamp: new Date(),
        };
        setMessages(prev => [...prev, errorMessage]);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: `Network error: ${error.message}`,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const toggleChat = () => {
    setShowChat(!showChat);
  };

  const startNewConversation = () => {
    setMessages([]);
    setConversationId(null);
    if (!showChat) {
      setShowChat(true);
    }
  };

  return (
    <>
      {/* Floating chat button */}
      <button
        onClick={toggleChat}
        className="fixed bottom-6 right-6 bg-gradient-to-r from-blue-500 to-indigo-600 text-white rounded-full w-14 h-14 flex items-center justify-center shadow-lg z-50 hover:from-blue-600 hover:to-indigo-700 transition-all transform hover:scale-105 duration-200"
        aria-label={showChat ? "Close chat" : "Open chat"}
      >
        <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
        </svg>
      </button>

      {/* Chat modal */}
      {showChat && (
        <div className="fixed bottom-24 right-6 w-full max-w-md h-[60vh] min-h-[400px] max-h-[calc(100vh-120px)] bg-white rounded-xl shadow-2xl border border-gray-200 flex flex-col z-50 overflow-hidden">
          {/* Chat header */}
          <div className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white p-4 flex justify-between items-center">
            <div className="flex items-center space-x-2">
              <div className="bg-white bg-opacity-20 p-1 rounded-full">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                </svg>
              </div>
              <h3 className="font-semibold text-lg">Todo Assistant</h3>
            </div>
            <div className="flex space-x-2">
              <button
                onClick={startNewConversation}
                className="text-white hover:text-blue-200 bg-white bg-opacity-20 p-1.5 rounded-full transition-colors"
                title="Start new conversation"
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clipRule="evenodd" />
                </svg>
              </button>
              <button
                onClick={toggleChat}
                className="text-white hover:text-blue-200 bg-white bg-opacity-20 p-1.5 rounded-full transition-colors"
                title="Close chat"
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </button>
            </div>
          </div>

          {/* Messages container */}
          <div className="flex-1 overflow-y-auto p-4 bg-gradient-to-b from-gray-50 to-gray-100">
            {messages.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-full text-gray-500">
                <div className="bg-gradient-to-r from-blue-100 to-indigo-100 p-4 rounded-full mb-4">
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12 text-blue-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                  </svg>
                </div>
                <p className="text-center text-gray-700 font-medium">Start a conversation with your Todo Assistant</p>
                <p className="text-sm mt-2 text-center text-gray-600">Try saying: "Add a task to buy groceries"</p>
                <p className="text-sm mt-1 text-center text-gray-600">Or: "Show my pending tasks"</p>
              </div>
            ) : (
              <div className="space-y-4">
                {messages.map((message) => (
                  <div
                    key={message.id}
                    className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-xs md:max-w-md px-4 py-3 rounded-2xl ${
                        message.role === 'user'
                          ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white rounded-br-none'
                          : 'bg-white text-gray-800 rounded-bl-none shadow-sm border border-gray-100'
                      }`}
                    >
                      <div className="whitespace-pre-wrap break-words">
                        {message.role === 'assistant' && message.content.includes('\n') && message.content.includes('[✓]') ? (
                          // Render task list specially
                          message.content.split('\n').map((line, idx) => (
                            <div key={idx} className={line.startsWith('You have ') || line.startsWith('You don\'t') ? 'font-semibold' : ''}>
                              {line.startsWith('You have ') || line.startsWith('You don\'t') ? (
                                <span className="font-semibold">{line}</span>
                              ) : line.trim() ? (
                                <span className="ml-2">{line}</span>
                              ) : (
                                <br />
                              )}
                            </div>
                          ))
                        ) : (
                          // Regular message rendering
                          message.content
                        )}
                      </div>
                      <div
                        className={`text-xs mt-1 ${
                          message.role === 'user' ? 'text-blue-100' : 'text-gray-500'
                        }`}
                      >
                        {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </div>
                    </div>
                  </div>
                ))}
                {isLoading && (
                  <div className="flex justify-start">
                    <div className="bg-white text-gray-800 px-4 py-3 rounded-2xl rounded-bl-none shadow-sm border border-gray-100 max-w-xs">
                      <div className="flex items-center space-x-2">
                        <div className="flex space-x-1">
                          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-75"></div>
                          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-150"></div>
                        </div>
                        <span className="text-sm text-gray-500 ml-2">Thinking...</span>
                      </div>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>
            )}
          </div>

          {/* Input area */}
          <div className="border-t border-gray-200 p-4 bg-white">
            <div className="flex space-x-2">
              <textarea
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message to add a task..."
                className="flex-1 border border-gray-300 rounded-xl px-4 py-3 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent shadow-sm transition-all"
                rows="1"
                disabled={isLoading}
                style={{ minHeight: '44px', maxHeight: '120px' }}
              />
              <button
                onClick={sendMessage}
                disabled={isLoading || !inputValue.trim()}
                className={`bg-gradient-to-r from-blue-500 to-indigo-600 text-white rounded-xl px-5 py-3 flex items-center justify-center shadow-sm transition-all ${
                  isLoading || !inputValue.trim() ? 'opacity-50 cursor-not-allowed' : 'hover:from-blue-600 hover:to-indigo-700 hover:shadow-md'
                }`}
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
                </svg>
              </button>
            </div>
            <p className="text-xs text-gray-500 mt-2 text-center">
              Try: "Add task to buy milk at night" or "Show my tasks"
            </p>
          </div>
        </div>
      )}
    </>
  );
};

export default ChatInterface;