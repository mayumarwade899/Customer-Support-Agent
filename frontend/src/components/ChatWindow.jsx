import { useState, useEffect, useRef } from "react";
import { sendMessage } from "../utils/api";
import ChatMessage from "./ChatMessage";
import ChatInput from "./ChatInput";

export default function ChatWindow() {
    const [messages, setMessages] = useState([])
    const [userId, setUserId] = useState(null)
    const [loading, setLoading] = useState(false)

    const endRef = useRef(null);
    useEffect(() => {
        if (endRef.current) {
            endRef.current.scrollIntoView({ behavior: "smooth" });
        }
    }, [messages]);

    const handleSend = async (text) => {
        if (!text.trim()) return;

        const newMsg = { role: "user", text };
        setMessages((prev) => [...prev, newMsg]);
        setLoading(true);

        const res = await sendMessage(text, userId);
        setLoading(false);

        if (res.user_id && !userId) setUserId(res.user_id);

        const reply = res.response || res.answer || res.error || "Something went wrong.";
        setMessages((prev) => [...prev, { role: "ai", text: reply }]);
    }

    return (
        <div  className="flex flex-col w-full max-w-2xl h-[80vh] mx-auto mt-10 bg-white shadow-xl rounded-2xl overflow-hidden border border-gray-200">
            <div className="p-4 bg-blue-600 text-white font-semibold text-lg">
            💬TechTrend AI Support Agent
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {messages.map((msg, i) => (
                    <ChatMessage key={i} role={msg.role} text={msg.text} />
                ))}
                {loading && <div className="text-gray-500 text-sm">Thinking...</div>}
                <div ref={endRef}></div>
            </div>
            

            <ChatInput onSend = {handleSend} />
        </div>
    )

}