import React, { useState, useRef, useEffect } from 'react';
import { X, Send, MessageCircle } from 'lucide-react';
import "../styles/modal.css";

interface ChatbotModalProps {
  onClose: () => void;
  companyName?: string;
}

interface Message {
  id: string;
  type: 'user' | 'ai';
  content: string;
  timestamp: Date;
}

const suggestedQuestions = [
  "What are the current open IPOs?",
  "Explain IPO risk factors",
  "How to evaluate an IPO?",
  "Compare recent IPOs"
];

export default function ChatbotModal({ onClose, companyName }: ChatbotModalProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    inputRef.current?.focus();
    // Initialize chat with company context
    if (companyName && companyName !== 'General IPO Analysis') {
      initializeChat();
    } else {
      // Default welcome message for general chat
      setMessages([{
        id: '1',
        type: 'ai',
        content: `Hello! I'm FinGuard AI Assistant. I can help you with IPO analysis, risk assessment, and investment insights. What would you like to know?`,
        timestamp: new Date()
      }]);
    }
  }, []);

  const initializeChat = async () => {
    console.log('[FRONTEND] Initializing chat for:', companyName);
    setMessages([{
      id: 'loading',
      type: 'ai',
      content: '🔄 Loading IPO data and analyzing prospectus...',
      timestamp: new Date()
    }]);
    setIsTyping(true);
    try {
      const response = await fetch('http://localhost:8000/api/rhp-chat-init', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          company_name: companyName
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const data = await response.json();
      console.log('[FRONTEND] Init response:', data);
      const aiMessage: Message = {
        id: Date.now().toString(),
        type: 'ai',
        content: data.response,
        timestamp: new Date(),
      };
      setMessages([aiMessage]);
    } catch (error) {
      console.error('[FRONTEND] Init error:', error);
      setMessages([{
        id: '1',
        type: 'ai',
        content: `Welcome! I'm analyzing ${companyName}. Ask me anything about this IPO!`,
        timestamp: new Date()
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isTyping) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: inputValue,
      timestamp: new Date(),
    };

    console.log('[FRONTEND] Sending message:', inputValue, 'for company:', companyName);
    setMessages(prev => [...prev, userMessage]);
    const messageToSend = inputValue;
    setInputValue('');
    setIsTyping(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: messageToSend,
          company_name: companyName || 'General'
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const data = await response.json();
      console.log('[FRONTEND] Chat response:', data);
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: data.response,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('[FRONTEND] Chat error:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: 'Sorry, I encountered an error. Please check if the backend is running on http://localhost:8000',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
      inputRef.current?.focus();
    }
  };

  const handleSuggestedQuestion = async (question: string) => {
    if (isTyping) return;
    console.log('[FRONTEND] Suggested question clicked:', question);
    
    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: question,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsTyping(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: question,
          company_name: companyName || 'General'
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const data = await response.json();
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: data.response,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('[FRONTEND] Chat error:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: 'Sorry, I encountered an error. Please check if the backend is running.',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const renderMarkdown = (text: string) => {
    // Convert **bold** to <strong>
    const boldText = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Convert line breaks
    const withBreaks = boldText.replace(/\n/g, '<br />');
    return withBreaks;
  };

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-3xl h-[80vh] flex flex-col">
        {/* Header */}
        <div style={{
          padding: '20px 24px',
          background: 'linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)',
          borderRadius: '16px 16px 0 0',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', color: 'white' }}>
            <div style={{ padding: '8px', background: 'rgba(255, 255, 255, 0.2)', borderRadius: '8px' }}>
              <MessageCircle size={24} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.25rem', fontWeight: '700', margin: 0 }}>FinGuard AI Assistant</h2>
              <p style={{ fontSize: '0.875rem', color: '#dbeafe', margin: 0 }}>Your IPO Analysis Companion</p>
            </div>
          </div>
          <button
            onClick={onClose}
            style={{
              color: 'white',
              background: 'transparent',
              border: 'none',
              borderRadius: '8px',
              padding: '8px',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
            onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(255, 255, 255, 0.2)'}
            onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
            aria-label="Close"
          >
            <X size={22} />
          </button>
        </div>

        {/* Messages */}
        <div style={{
          flex: 1,
          overflowY: 'auto',
          padding: '24px',
          background: 'linear-gradient(180deg, #f0f9ff 0%, #ffffff 100%)'
        }}>
          <div className="max-w-3xl mx-auto space-y-6">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-3 ${message.type === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
              >
                <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                  message.type === 'user' 
                    ? 'bg-gradient-to-br from-blue-500 to-blue-600 text-white' 
                    : 'bg-gradient-to-br from-emerald-500 to-emerald-600 text-white'
                }`}>
                  {message.type === 'user' ? '👤' : '🤖'}
                </div>

                <div className={`flex-1 max-w-[75%] ${
                  message.type === 'user' ? 'items-end' : 'items-start'
                } flex flex-col`}>
                  <div style={{
                    borderRadius: message.type === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                    padding: '12px 20px',
                    boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)',
                    background: message.type === 'user' 
                      ? 'linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)' 
                      : 'white',
                    color: message.type === 'user' ? 'white' : '#1f2937',
                    border: message.type === 'user' ? 'none' : '1px solid #e5e7eb'
                  }}>
                    <div 
                      style={{ fontSize: '15px', lineHeight: '1.6' }}
                      dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
                    />
                  </div>
                  <span className={`text-xs mt-1.5 px-2 ${
                    message.type === 'user' ? 'text-gray-500 text-right' : 'text-gray-400'
                  }`}>
                    {message.timestamp.toLocaleTimeString('en-US', {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </span>
                </div>
              </div>
            ))}

            {isTyping && (
              <div className="flex gap-3">
                <div className="flex-shrink-0 w-10 h-10 rounded-full bg-gradient-to-br from-emerald-500 to-emerald-600 text-white flex items-center justify-center">
                  <div className="animate-spin" style={{ fontSize: '20px' }}>⚙️</div>
                </div>
                <div className="bg-white border border-gray-200 rounded-2xl rounded-tl-sm px-5 py-4 shadow-sm">
                  <div className="flex items-center gap-2">
                    <div className="flex gap-1.5">
                      <span className="w-2.5 h-2.5 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
                      <span className="w-2.5 h-2.5 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
                      <span className="w-2.5 h-2.5 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
                    </div>
                    <span className="text-sm text-gray-500 ml-2">Analyzing...</span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Suggested Questions */}
        {messages.length <= 1 && !isTyping && (
          <div className="px-6 py-4 border-t border-gray-200 bg-gray-50">
            <p className="text-xs font-semibold text-gray-600 mb-3">💡 Quick Questions:</p>
            <div className="flex flex-wrap gap-2">
              {(companyName && companyName !== 'General IPO Analysis' ? [
                "What are the key financial highlights?",
                "Analyze the main risk factors",
                "What is the business model?",
                "Should I invest in this IPO?"
              ] : suggestedQuestions).map((question, index) => (
                <button
                  key={index}
                  onClick={() => handleSuggestedQuestion(question)}
                  disabled={isTyping}
                  className="text-sm px-4 py-2 bg-white hover:bg-blue-50 text-gray-700 hover:text-blue-700 rounded-lg transition-all border border-gray-300 hover:border-blue-300 shadow-sm disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {question}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Disclaimer */}
        <div style={{
          padding: '12px 24px',
          background: '#fef3c7',
          borderTop: '1px solid #fbbf24',
          fontSize: '12px',
          color: '#92400e',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          <span style={{ fontSize: '16px' }}>⚠️</span>
          <span><strong>Disclaimer:</strong> This is informational only, not investment advice. Consult a financial advisor before investing.</span>
        </div>

        {/* Input */}
        <div className="p-6 border-t border-gray-200 bg-white rounded-b-2xl">
          <div className="flex gap-3">
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask about IPOs, risks, or investment strategies..."
              className="flex-1 px-5 py-3.5 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-[15px] shadow-sm"
              disabled={isTyping}
            />
            <button
              onClick={handleSendMessage}
              disabled={!inputValue.trim() || isTyping}
              className="px-6 py-3.5 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-sm font-medium"
              aria-label="Send message"
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}