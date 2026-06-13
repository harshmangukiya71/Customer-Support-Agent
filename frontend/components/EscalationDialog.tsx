"use client";

import React, { useState } from "react";
import {
  AlertTriangle,
  X,
  Copy,
  Download,
  Send,
} from "lucide-react";

interface HandoffPackage {
  persona: string;
  customer_query: string;
  retrieved_context: string;
  generated_response: string;
  persona_confidence: number;
  retrieval_confidence: number;
  summary: string;
  reason_for_escalation: string;
  escalation_timestamp: string;
  conversation_history: Array<any>;
}

interface EscalationDialogProps {
  isOpen: boolean;
  handoffPackage?: HandoffPackage;
  agentAssigned?: string;
  onClose: () => void;
  onConfirm: () => void;
}

export const EscalationDialog: React.FC<EscalationDialogProps> = ({
  isOpen,
  handoffPackage,
  agentAssigned,
  onClose,
  onConfirm,
}) => {
  const [copied, setCopied] = useState(false);

  if (!isOpen || !handoffPackage) return null;

  const copyToClipboard = () => {
    const text = handoffPackage.summary;
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const downloadHandoff = () => {
    const element = document.createElement("a");
    const file = new Blob([handoffPackage.summary], { type: "text/plain" });
    element.href = URL.createObjectURL(file);
    element.download = `handoff-${new Date().getTime()}.txt`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="sticky top-0 bg-orange-100 border-b-2 border-orange-500 p-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertTriangle className="text-orange-600" size={24} />
            <h2 className="text-lg font-bold text-orange-900">
              Escalation to Human Agent
            </h2>
          </div>
          <button
            onClick={onClose}
            className="text-orange-600 hover:text-orange-900"
          >
            <X size={24} />
          </button>
        </div>

        <div className="p-6 space-y-4">
          {/* Agent Assignment */}
          {agentAssigned && (
            <div className="bg-green-50 border border-green-200 rounded p-4">
              <p className="text-sm text-gray-600">
                <span className="font-semibold">Assigned Agent:</span> {agentAssigned}
              </p>
              <p className="text-xs text-green-600 mt-1">
                A support specialist will be with you shortly
              </p>
            </div>
          )}

          {/* Escalation Reason */}
          <div className="bg-red-50 border border-red-200 rounded p-4">
            <p className="text-sm text-gray-700">
              <span className="font-semibold text-red-700">Reason:</span>{" "}
              {handoffPackage.reason_for_escalation}
            </p>
          </div>

          {/* Persona Information */}
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-blue-50 border border-blue-200 rounded p-3">
              <p className="text-xs text-gray-600">Detected Persona</p>
              <p className="text-sm font-semibold text-blue-900">
                {handoffPackage.persona}
              </p>
              <p className="text-xs text-blue-700">
                Confidence: {(handoffPackage.persona_confidence * 100).toFixed(0)}%
              </p>
            </div>
            <div className="bg-purple-50 border border-purple-200 rounded p-3">
              <p className="text-xs text-gray-600">Retrieval Confidence</p>
              <p className="text-sm font-semibold text-purple-900">
                {(handoffPackage.retrieval_confidence * 100).toFixed(0)}%
              </p>
              <p className="text-xs text-purple-700">Knowledge base match</p>
            </div>
          </div>

          {/* Customer Query */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Customer Query
            </label>
            <div className="bg-gray-100 rounded p-3 text-sm text-gray-700 max-h-24 overflow-y-auto">
              {handoffPackage.customer_query}
            </div>
          </div>

          {/* Generated Response */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              AI Generated Response
            </label>
            <div className="bg-gray-100 rounded p-3 text-sm text-gray-700 max-h-24 overflow-y-auto">
              {handoffPackage.generated_response}
            </div>
          </div>

          {/* Retrieved Context */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Knowledge Base Context
            </label>
            <div className="bg-gray-100 rounded p-3 text-sm text-gray-700 max-h-24 overflow-y-auto">
              {handoffPackage.retrieved_context || "No relevant context found"}
            </div>
          </div>

          {/* Escalation Time */}
          <div className="text-xs text-gray-500 text-right">
            Escalated at:{" "}
            {new Date(handoffPackage.escalation_timestamp).toLocaleString()}
          </div>
        </div>

        {/* Actions */}
        <div className="bg-gray-100 border-t p-4 flex gap-2 justify-end">
          <button
            onClick={copyToClipboard}
            className="flex items-center gap-2 px-4 py-2 bg-gray-200 text-gray-700 rounded hover:bg-gray-300 transition"
          >
            <Copy size={16} />
            {copied ? "Copied!" : "Copy Summary"}
          </button>
          <button
            onClick={downloadHandoff}
            className="flex items-center gap-2 px-4 py-2 bg-gray-200 text-gray-700 rounded hover:bg-gray-300 transition"
          >
            <Download size={16} />
            Download
          </button>
          <button
            onClick={onConfirm}
            className="flex items-center gap-2 px-6 py-2 bg-orange-500 text-white rounded hover:bg-orange-600 transition"
          >
            <Send size={16} />
            Connect to Agent
          </button>
        </div>
      </div>
    </div>
  );
};
