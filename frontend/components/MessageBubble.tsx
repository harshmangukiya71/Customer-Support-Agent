"use client";

import React from "react";
import { MessageCircle, AlertCircle, Zap } from "lucide-react";

interface MessageBubbleProps {
  type: "user" | "agent";
  content: string;
  persona?: string;
  confidence?: number;
  sources?: string[];
  isEscalated?: boolean;
  timestamp?: Date;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({
  type,
  content,
  persona,
  confidence,
  sources,
  isEscalated,
  timestamp,
}) => {
  const isUser = type === "user";

  const getPersonaColor = (persona: string) => {
    switch (persona) {
      case "Technical Expert":
        return "bg-blue-100 text-blue-900";
      case "Frustrated User":
        return "bg-red-100 text-red-900";
      case "Business Executive":
        return "bg-purple-100 text-purple-900";
      default:
        return "bg-gray-100 text-gray-900";
    }
  };

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-xs lg:max-w-md px-4 py-3 rounded-lg ${
          isUser
            ? "bg-blue-500 text-white rounded-br-none"
            : "bg-gray-200 text-gray-900 rounded-bl-none"
        } ${isEscalated ? "border-2 border-orange-500" : ""}`}
      >
        <p className="text-sm leading-relaxed">{content}</p>

        {!isUser && persona && (
          <div className="mt-3 space-y-2 text-xs">
            <div className={`px-2 py-1 rounded ${getPersonaColor(persona)}`}>
              <span className="font-semibold">{persona}</span>
              {confidence && (
                <span className="ml-1">
                  ({(confidence * 100).toFixed(0)}% confidence)
                </span>
              )}
            </div>

            {sources && sources.length > 0 && (
              <div className="bg-gray-300 text-gray-800 px-2 py-1 rounded">
                <span className="font-semibold text-xs">Sources: </span>
                {sources.join(", ")}
              </div>
            )}

            {isEscalated && (
              <div className="bg-orange-100 text-orange-800 px-2 py-1 rounded flex items-center gap-1">
                <AlertCircle size={14} />
                <span>Escalated to human agent</span>
              </div>
            )}
          </div>
        )}

        {timestamp && (
          <div className="text-xs mt-2 opacity-70">
            {timestamp.toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </div>
        )}
      </div>
    </div>
  );
};
