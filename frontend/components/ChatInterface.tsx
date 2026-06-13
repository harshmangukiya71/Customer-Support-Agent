"use client";

import React, { useState, useRef, useEffect } from "react";
import { Send, AlertCircle, Loader } from "lucide-react";
import { supportAPI } from "@/lib/api";
import { MessageBubble } from "./MessageBubble";
import { EscalationDialog } from "./EscalationDialog";

interface Message {
  id: string;
  type: "user" | "agent";
  content: string;
  persona?: string;
  confidence?: number;
  sources?: string[];
  isEscalated?: boolean;
  timestamp: Date;
  escalationData?: any;
}

export const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showEscalation, setShowEscalation] = useState(false);
  const [escalationData, setEscalationData] = useState<any>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [systemHealth, setSystemHealth] = useState<any>(null);

  // Check system health on mount
  useEffect(() => {
    const checkHealth = async () => {
      const health = await supportAPI.checkHealth();
      setSystemHealth(health);
    };
    checkHealth();
  }, []);

  // Scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage: Message = {
      id: `user-${Date.now()}`,
      type: "user",
      content: input,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setError(null);
    setLoading(true);

    try {
      const response = await supportAPI.sendQuery(input, messages);

      const agentMessage: Message = {
        id: `agent-${Date.now()}`,
        type: "agent",
        content: response.response,
        persona: response.persona,
        confidence: response.persona_confidence,
        sources: response.retrieved_sources,
        isEscalated: response.escalate,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, agentMessage]);

      // Check if escalation is needed
      if (response.escalate) {
        setTimeout(() => {
          handleEscalation();
        }, 1000);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  const handleEscalation = async () => {
    if (messages.length === 0) return;

    const lastUserMessage = [...messages]
      .reverse()
      .find((msg) => msg.type === "user");
    if (!lastUserMessage) return;

    try {
      const response = await supportAPI.escalateQuery(lastUserMessage.content, messages);
      setEscalationData(response);
      setShowEscalation(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Escalation failed");
    }
  };

  const handleEscalationConfirm = () => {
    setShowEscalation(false);
    const escalationMessage: Message = {
      id: `escalation-${Date.now()}`,
      type: "agent",
      content:
        "Your issue has been escalated to our support team. A human agent will be with you shortly.",
      isEscalated: true,
      timestamp: new Date(),
      escalationData,
    };
    setMessages((prev) => [...prev, escalationMessage]);
  };

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-600 text-white p-4 shadow-lg">
        <h1 className="text-2xl font-bold">Support Agent</h1>
        <p className="text-sm text-blue-100">
          Persona-Adaptive AI Support with Knowledge Base Retrieval
        </p>
        {systemHealth && (
          <div className="mt-2 text-xs">
            <span
              className={`inline-block px-2 py-1 rounded ${
                systemHealth.kb_loaded
                  ? "bg-green-500 text-white"
                  : "bg-yellow-500 text-white"
              }`}
            >
              KB: {systemHealth.kb_chunks} chunks loaded
            </span>
          </div>
        )}
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="h-full flex flex-col items-center justify-center text-center">
            <div className="text-6xl mb-4">🤖</div>
            <h2 className="text-2xl font-bold text-gray-700 mb-2">
              Welcome to Support Agent
            </h2>
            <p className="text-gray-600 max-w-md mb-4">
              I'm an AI-powered support assistant that:
            </p>
            <ul className="text-left space-y-2 text-gray-600 max-w-md">
              <li>✓ Detects your communication style (Technical, Frustrated, Executive)</li>
              <li>✓ Retrieves relevant information from our knowledge base</li>
              <li>✓ Adapts responses to your persona</li>
              <li>✓ Escalates to human support when needed</li>
            </ul>
            <p className="text-sm text-gray-500 mt-6">
              Ask me anything about our services!
            </p>
          </div>
        )}

        {messages.map((message) => (
          <MessageBubble
            key={message.id}
            type={message.type}
            content={message.content}
            persona={message.persona}
            confidence={message.confidence}
            sources={message.sources}
            isEscalated={message.isEscalated}
            timestamp={message.timestamp}
          />
        ))}

        {loading && (
          <div className="flex items-center gap-2 text-gray-600">
            <Loader className="animate-spin" size={20} />
            <span>Processing your message...</span>
          </div>
        )}

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded flex items-center gap-2">
            <AlertCircle size={20} />
            <span>{error}</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 p-4 shadow-lg">
        <form onSubmit={handleSendMessage} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your support question..."
            disabled={loading}
            className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-6 py-3 rounded-lg flex items-center gap-2 transition"
          >
            <Send size={20} />
            Send
          </button>
        </form>
      </div>

      {/* Escalation Dialog */}
      <EscalationDialog
        isOpen={showEscalation}
        handoffPackage={escalationData?.handoff_package}
        agentAssigned={escalationData?.agent_assigned}
        onClose={() => setShowEscalation(false)}
        onConfirm={handleEscalationConfirm}
      />
    </div>
  );
};
