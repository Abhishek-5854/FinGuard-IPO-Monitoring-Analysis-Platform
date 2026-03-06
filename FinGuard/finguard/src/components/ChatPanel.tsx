import { useState, useRef, useEffect } from 'react';
import { MessageCircle, Send, X, Minimize2, Maximize2, Sparkles, FileText } from 'lucide-react';

interface Message {
  id: string;
  type: 'user' | 'ai';
  content: string;
  timestamp: Date;
}

interface ChatPanelProps {
  companyName: string;
  isCollapsed: boolean;
  onToggleCollapse: () => void;
}

const quickActions = [
  { id: 'summarize', label: 'Summarize Prospectus', icon: '📄' },
  { id: 'risk', label: 'Explain Risk', icon: '⚠️' },
  { id: 'compare', label: 'Compare IPOs', icon: '⚖️' },
  { id: 'rhp', label: 'Download RHP', icon: '📋' },
];

const aiResponses: Record<string, Record<string, string>> = {
  'TechVision Ltd.': {
    summarize: 'TechVision Ltd. is a SaaS company seeking ₹2,500 Cr. with a price band of ₹450-475. The company has demonstrated 45% YoY revenue growth with strong client retention (94%). Key highlights include low debt (0.3 D/E ratio), experienced management, and strategic partnerships. However, investors should note limited geographic diversification and dependency on top 3 clients (35% of revenue).',
    risk: 'The primary risk factors for TechVision Ltd. include: 1) High valuation compared to sector peers which may limit short-term gains, 2) Revenue concentration with top 3 clients contributing 35% - client loss could significantly impact financials, 3) Limited geographic presence increases market-specific risks. The overall risk score of 6.5/10 reflects moderate-high risk with strong fundamentals offsetting concentration concerns.',
    compare: 'Compared to other open IPOs, TechVision Ltd. offers higher growth potential but at premium valuation. GreenEnergy Corp. has lower risk (5.2/10) with policy support but sector-specific challenges. AutoDrive Systems has similar risk (6.8/10) with EV exposure providing growth catalysts. TechVision stands out for software margins and recurring revenue model.',
  },
  'GreenEnergy Corp.': {
    summarize: 'GreenEnergy Corp. is raising ₹1,800 Cr. at ₹320-350 price band in the renewable energy sector. The company benefits from strong government policy support and has a healthy order book. Operating with an asset-light model and ESG-focused portfolio, it shows medium-high gain potential with a lower risk score of 5.2/10.',
    risk: 'Key risks for GreenEnergy Corp. include: 1) High dependency on government policies and incentives - policy changes could impact profitability, 2) Intense competition in the renewable sector with multiple players, 3) Working capital intensive nature requiring continuous funding. Despite these risks, the risk score of 5.2/10 is favorable due to strong fundamentals and sector tailwinds.',
    compare: 'GreenEnergy Corp. has the lowest risk profile (5.2/10) among current open IPOs. While TechVision offers higher growth (45% YoY), GreenEnergy provides more stable, policy-backed returns. Compared to AutoDrive Systems, both have sector-specific advantages - GreenEnergy in renewables, AutoDrive in EV components.',
  },
  'HealthPlus Pharma': {
    summarize: 'HealthPlus Pharma is seeking ₹3,200 Cr. at ₹680-720, the largest issue size currently. The pharmaceutical company has diverse products, USFDA approved facilities, and strong R&D investments. However, pending regulatory compliance issues and patent expiration risks contribute to a higher risk score of 7.2/10 with medium gain potential.',
    risk: 'HealthPlus Pharma carries elevated risk (7.2/10) due to: 1) Pending regulatory compliance issues that could delay product launches, 2) Patent expiration on key products affecting revenue, 3) Price control regulations impacting margins, 4) High working capital requirements. The pharmaceutical sector faces stringent regulatory oversight, making compliance issues particularly concerning for investors.',
    compare: 'HealthPlus Pharma has the highest risk score (7.2/10) among upcoming IPOs. While offering exposure to pharma sector growth, it faces more challenges than TechVision or GreenEnergy. The issue size of ₹3,200 Cr. is largest, but regulatory headwinds and medium gain potential suggest cautious approach compared to peers.',
  },
  'AutoDrive Systems': {
    summarize: 'AutoDrive Systems is an automotive component manufacturer raising ₹2,100 Cr. at ₹520-560. The company has 42% export revenue, strong Tier-1 OEM partnerships, and exposure to the EV transition. With backward integration benefits and growing EV portfolio, it shows high gain potential despite cyclical industry exposure (risk: 6.8/10).',
    risk: 'AutoDrive Systems risk profile (6.8/10) stems from: 1) Cyclical automotive industry exposure - economic downturns impact demand, 2) Raw material price volatility affecting margins, 3) Dependency on auto sector growth and OEM relationships. However, EV component exposure and export diversification provide risk mitigation. The transition to electric vehicles presents both opportunity and execution risk.',
    compare: 'AutoDrive Systems (6.8 risk) sits between TechVision (6.5) and HealthPlus Pharma (7.2). While TechVision offers software margins, AutoDrive provides manufacturing scale and EV exposure. Compared to GreenEnergy (5.2), AutoDrive has higher risk but also higher growth potential through automotive electrification trends.',
  },
  'FinTech Solutions': {
    summarize: 'FinTech Solutions is a digital payments player seeking ₹1,500 Cr. at ₹280-310. Despite strategic investor backing and scalable technology platform, the company has reported continuous losses for 3 years. High customer acquisition costs and intense competition contribute to the highest risk score of 8.1/10 with low gain potential.',
    risk: 'FinTech Solutions carries significant risk (8.1/10) due to: 1) Continuous losses for past 3 years with unclear path to profitability, 2) Elevated customer acquisition costs eroding unit economics, 3) Intense competition from established players and new entrants, 4) Regulatory uncertainty in digital payments space. The low gain potential reflects limited upside given current challenges.',
    compare: 'FinTech Solutions has the highest risk (8.1/10) and lowest gain potential among all IPOs. Unlike profitable companies like TechVision or GreenEnergy, FinTech is pre-profitable with challenging unit economics. Even compared to HealthPlus Pharma (7.2 risk), FinTech faces more fundamental business model concerns. Investors should avoid unless comfortable with high-risk, long-term bet.',
  },
  'SmartHome Tech': {
    summarize: 'SmartHome Tech is raising ₹950 Cr. at ₹185-210, offering IoT-enabled home automation solutions. The company targets the premium segment with 22% EBITDA margins and subscription revenue model. Patent portfolio provides competitive protection. Risk score of 5.8/10 with medium-high gain potential reflects niche positioning and technology risks.',
    risk: 'SmartHome Tech risks (5.8/10) include: 1) Currently limited market size restricting rapid scaling, 2) Price-sensitive market segment may resist premium positioning, 3) Technology obsolescence risk in fast-evolving IoT space. However, high margins (22% EBITDA), subscription model providing recurring revenue, and patent protection partially offset these concerns.',
    compare: 'SmartHome Tech (5.8 risk) offers niche IoT exposure versus broader tech play in TechVision. Risk is slightly higher than GreenEnergy (5.2) but lower than most peers. The smallest issue size (₹950 Cr.) and premium positioning differentiate it. High margins (22%) exceed TechVision, but market size limitations cap growth compared to larger addressable markets of competitors.',
  },
};

export function ChatPanel({ companyName, isCollapsed, onToggleCollapse }: ChatPanelProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'ai',
      content: `Hello! I'm FinGuard Assistant. I can help you analyze ${companyName} and other IPOs. Ask me about risks, opportunities, or use the quick actions below.`,
      timestamp: new Date(),
    },
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Update welcome message when company changes
    setMessages([
      {
        id: Date.now().toString(),
        type: 'ai',
        content: `I've switched to analyzing ${companyName}. How can I help you understand this IPO better?`,
        timestamp: new Date(),
      },
    ]);
  }, [companyName]);

  const generateAIResponse = async (userMessage: string): Promise<string> => {
    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage,
          company_name: companyName
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        return data.response;
      } else {
        throw new Error('API request failed');
      }
    } catch (error) {
      // Fallback to local responses if API fails
      const lowerMessage = userMessage.toLowerCase();
      const companyData = aiResponses[companyName] || aiResponses['TechVision Ltd.'];

      if (lowerMessage.includes('risk') || lowerMessage.includes('risky')) {
        return companyData.risk;
      } else if (lowerMessage.includes('summary') || lowerMessage.includes('summarize') || lowerMessage.includes('overview')) {
        return companyData.summarize;
      } else if (lowerMessage.includes('compare') || lowerMessage.includes('comparison') || lowerMessage.includes('versus')) {
        return companyData.compare;
      } else {
        return `I can help you with specific information about ${companyName}. Try asking about risks, comparing with other IPOs, or use the quick action buttons below for detailed analysis.`;
      }
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: inputValue,
      timestamp: new Date(),
    };

    const messageToSend = inputValue;
    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setIsTyping(true);

    try {
      const aiResponse = await generateAIResponse(messageToSend);
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: aiResponse,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleQuickAction = async (actionId: string) => {
    const actionLabels: Record<string, string> = {
      summarize: 'Summarize the prospectus for this IPO',
      risk: 'Explain the risk factors',
      compare: 'Compare this IPO with others',
    };

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: actionLabels[actionId],
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);

    try {
      const aiResponse = await generateAIResponse(actionLabels[actionId]);
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: aiResponse,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: 'Sorry, I encountered an error processing your request.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleRHPDownload = async () => {
    try {
      // Get RHP files list
      const response = await fetch('http://localhost:8000/api/rhp-files');
      const data = await response.json();
      
      // Find matching file for current company
      const matchingFile = data.files.find((file: any) => 
        file.company_name.toLowerCase().includes(companyName.toLowerCase().split(' ')[0]) ||
        companyName.toLowerCase().includes(file.company_name.toLowerCase().split(' ')[0])
      );
      
      if (matchingFile) {
        // Download the file
        window.open(`http://localhost:8000${matchingFile.file_path}`, '_blank');
        
        // Add message to chat
        const aiMessage: Message = {
          id: Date.now().toString(),
          type: 'ai',
          content: `📋 RHP document for ${companyName} is being downloaded. The file contains detailed prospectus information including financial statements, risk factors, and company details.`,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, aiMessage]);
      } else {
        const aiMessage: Message = {
          id: Date.now().toString(),
          type: 'ai',
          content: `Sorry, RHP document for ${companyName} is not available in our downloads. Please check back later or contact support.`,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, aiMessage]);
      }
    } catch (error) {
      const aiMessage: Message = {
        id: Date.now().toString(),
        type: 'ai',
        content: 'Error accessing RHP files. Please try again later.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);
    }
  };

  if (isCollapsed) {
    return (
      <button
        onClick={onToggleCollapse}
        className="fixed bottom-6 right-6 w-14 h-14 bg-[#1e3a5f] text-white rounded-full shadow-lg hover:bg-[#2d4f73] transition-all flex items-center justify-center z-50"
        aria-label="Open chat"
      >
        <MessageCircle size={24} />
        <span className="absolute -top-1 -right-1 w-3 h-3 bg-green-500 rounded-full animate-pulse"></span>
      </button>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 shadow-sm flex flex-col h-full">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-200 bg-gradient-to-r from-[#1e3a5f] to-[#2d4f73] rounded-t-lg flex items-center justify-between">
        <div className="flex items-center gap-2 text-white">
          <Sparkles size={20} />
          <span>FinGuard Assistant</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={onToggleCollapse}
            className="p-1 text-white/80 hover:text-white hover:bg-white/10 rounded transition-colors"
            aria-label="Minimize chat"
          >
            <Minimize2 size={18} />
          </button>
        </div>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[85%] rounded-lg px-4 py-3 ${
                message.type === 'user'
                  ? 'bg-[#1e3a5f] text-white'
                  : 'bg-white border border-gray-200 text-gray-800'
              }`}
            >
              {message.type === 'ai' && (
                <div className="flex items-center gap-2 mb-2">
                  <div className="w-6 h-6 bg-gradient-to-br from-green-400 to-green-600 rounded-full flex items-center justify-center">
                    <Sparkles size={14} className="text-white" />
                  </div>
                  <span className="text-xs text-gray-500">AI Assistant</span>
                </div>
              )}
              <p className="text-sm leading-relaxed">{message.content}</p>
              <p className={`text-xs mt-2 ${message.type === 'user' ? 'text-blue-200' : 'text-gray-400'}`}>
                {message.timestamp.toLocaleTimeString('en-US', {
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </p>
            </div>
          </div>
        ))}
        
        {isTyping && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-lg px-4 py-3">
              <div className="flex items-center gap-2">
                <div className="w-6 h-6 bg-gradient-to-br from-green-400 to-green-600 rounded-full flex items-center justify-center">
                  <Sparkles size={14} className="text-white" />
                </div>
                <div className="flex gap-1">
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
                </div>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Actions */}
      <div className="px-4 py-3 border-t border-gray-200 bg-white">
        <p className="text-xs text-gray-500 mb-2">Quick Actions:</p>
        <div className="flex flex-wrap gap-2">
          {quickActions.map((action) => (
            <button
              key={action.id}
              onClick={() => {
                if (action.id === 'rhp') {
                  handleRHPDownload();
                } else {
                  handleQuickAction(action.id);
                }
              }}
              className="flex items-center gap-1 px-3 py-1.5 text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-full transition-colors border border-gray-300"
            >
              <span>{action.icon}</span>
              <span>{action.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Input Area */}
      <div className="p-4 border-t border-gray-200 bg-white rounded-b-lg">
        <div className="flex gap-2">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about risks, valuation, or comparisons..."
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1e3a5f] focus:border-transparent text-sm"
          />
          <button
            onClick={() => handleSendMessage()}
            disabled={!inputValue.trim()}
            className="px-4 py-2 bg-[#1e3a5f] text-white rounded-lg hover:bg-[#2d4f73] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            aria-label="Send message"
          >
            <Send size={18} />
          </button>
        </div>
      </div>
    </div>
  );
}
