import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader, Heart, Activity, AlertCircle, Phone, Calendar, Pill } from 'lucide-react';

const MedicalChatbot = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      text: 'Hello! I\'m your medical assistant. I can help you with:\n\n• Symptoms and diagnoses\n• Medication information\n• Appointment scheduling\n• General health questions\n\nHow can I assist you today?',
      timestamp: new Date()
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Simulated AI responses based on keywords
  const generateResponse = (userMessage) => {
    const lowerMessage = userMessage.toLowerCase();
    
    if (lowerMessage.includes('symptom') || lowerMessage.includes('pain') || lowerMessage.includes('fever')) {
      return 'I understand you\'re experiencing symptoms. Could you please describe:\n\n• When did the symptoms start?\n• How severe are they (1-10)?\n• Any other accompanying symptoms?\n\nPlease note: For serious or emergency symptoms, contact emergency services immediately.';
    }
    
    if (lowerMessage.includes('appointment') || lowerMessage.includes('schedule')) {
      return 'I can help you schedule an appointment. Here are our available specialties:\n\n• General Practice\n• Cardiology\n• Dermatology\n• Pediatrics\n\nWhich specialty would you like to book with?';
    }
    
    if (lowerMessage.includes('medication') || lowerMessage.includes('medicine') || lowerMessage.includes('drug')) {
      return 'I can provide information about medications. Please note:\n\n⚠️ Always consult with your healthcare provider before starting any medication\n💊 Take medications as prescribed\n📋 Keep track of any side effects\n\nWhat medication would you like to know about?';
    }
    
    if (lowerMessage.includes('emergency') || lowerMessage.includes('urgent')) {
      return '🚨 If this is a medical emergency:\n\n• Call emergency services immediately\n• Go to the nearest emergency room\n• Contact your local emergency number\n\nFor urgent but non-emergency issues, please contact your healthcare provider directly.';
    }
    
    if (lowerMessage.includes('thank') || lowerMessage.includes('thanks')) {
      return 'You\'re welcome! Is there anything else I can help you with today? Your health is important to us.';
    }
    
    // Default response
    return 'I\'m here to help with your medical questions. I can assist with:\n\n• Understanding symptoms\n• Medication information\n• Scheduling appointments\n• General health guidance\n\nCould you please provide more details about what you need help with?';
  };

  const handleSend = async () => {
    if (!inputText.trim()) return;

    const userMessage = {
      id: messages.length + 1,
      type: 'user',
      text: inputText,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsLoading(true);

    // Simulate API delay
    setTimeout(() => {
      const botResponse = {
        id: messages.length + 2,
        type: 'bot',
        text: generateResponse(inputText),
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, botResponse]);
      setIsLoading(false);
    }, 1000);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const QuickAction = ({ icon: Icon, label, onClick }) => (
    <button
      onClick={onClick}
      className="flex items-center gap-2 px-4 py-2 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors text-sm"
    >
      <Icon size={16} />
      {label}
    </button>
  );

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-blue-50 to-indigo-50">
      {/* Header */}
      <div className="bg-white shadow-md border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="bg-gradient-to-br from-blue-500 to-indigo-600 p-2 rounded-xl">
                <Activity className="text-white" size={24} />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-800">Medical Assistant</h1>
                <p className="text-sm text-gray-500">AI-Powered Healthcare Support</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <div className="flex items-center gap-2 px-3 py-1.5 bg-green-100 text-green-700 rounded-full text-sm font-medium">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                Online
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white border-b border-gray-200 px-6 py-3">
        <div className="max-w-6xl mx-auto">
          <div className="flex gap-2 overflow-x-auto pb-2">
            <QuickAction 
              icon={AlertCircle} 
              label="Report Symptoms" 
              onClick={() => setInputText("I have symptoms I'd like to discuss")}
            />
            <QuickAction 
              icon={Calendar} 
              label="Book Appointment" 
              onClick={() => setInputText("I'd like to schedule an appointment")}
            />
            <QuickAction 
              icon={Pill} 
              label="Medication Info" 
              onClick={() => setInputText("I need information about a medication")}
            />
            <QuickAction 
              icon={Phone} 
              label="Emergency Help" 
              onClick={() => setInputText("This is urgent")}
            />
          </div>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-6 py-6">
        <div className="max-w-4xl mx-auto space-y-6">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex gap-3 ${message.type === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
            >
              {/* Avatar */}
              <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                message.type === 'bot' 
                  ? 'bg-gradient-to-br from-blue-500 to-indigo-600' 
                  : 'bg-gradient-to-br from-purple-500 to-pink-600'
              }`}>
                {message.type === 'bot' ? (
                  <Bot className="text-white" size={20} />
                ) : (
                  <User className="text-white" size={20} />
                )}
              </div>

              {/* Message Bubble */}
              <div className={`flex-1 max-w-2xl ${message.type === 'user' ? 'flex justify-end' : ''}`}>
                <div className={`rounded-2xl px-4 py-3 ${
                  message.type === 'bot'
                    ? 'bg-white shadow-md border border-gray-100'
                    : 'bg-gradient-to-br from-blue-500 to-indigo-600 text-white shadow-lg'
                }`}>
                  <p className={`whitespace-pre-line text-sm leading-relaxed ${
                    message.type === 'bot' ? 'text-gray-800' : 'text-white'
                  }`}>
                    {message.text}
                  </p>
                  <p className={`text-xs mt-2 ${
                    message.type === 'bot' ? 'text-gray-400' : 'text-blue-100'
                  }`}>
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </p>
                </div>
              </div>
            </div>
          ))}

          {/* Loading Indicator */}
          {isLoading && (
            <div className="flex gap-3">
              <div className="flex-shrink-0 w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center">
                <Bot className="text-white" size={20} />
              </div>
              <div className="bg-white rounded-2xl px-4 py-3 shadow-md border border-gray-100">
                <div className="flex gap-2">
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 shadow-lg">
        <div className="max-w-4xl mx-auto px-6 py-4">
          <div className="flex gap-3 items-end">
            <div className="flex-1 relative">
              <textarea
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your medical question here..."
                className="w-full px-4 py-3 pr-12 border-2 border-gray-200 rounded-xl focus:border-blue-500 focus:outline-none resize-none text-sm"
                rows="1"
                style={{ minHeight: '44px', maxHeight: '120px' }}
              />
            </div>
            <button
              onClick={handleSend}
              disabled={!inputText.trim() || isLoading}
              className="bg-gradient-to-r from-blue-500 to-indigo-600 text-white p-3 rounded-xl hover:from-blue-600 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl"
            >
              {isLoading ? (
                <Loader className="animate-spin" size={20} />
              ) : (
                <Send size={20} />
              )}
            </button>
          </div>
          <p className="text-xs text-gray-500 mt-2 text-center">
            ⚠️ This chatbot provides general information only. Always consult healthcare professionals for medical advice.
          </p>
        </div>
      </div>
    </div>
  );
};

export default MedicalChatbot;