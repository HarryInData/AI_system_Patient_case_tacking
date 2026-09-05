"use client";

import React, { useState, useEffect, useRef } from "react";
import { Mic, MicOff, Volume2, ArrowRight, CheckCircle, AlertTriangle, Send, Loader2, RefreshCw } from "lucide-react";

export default function PatientKioskApp() {
  const [step, setStep] = useState<"LANGUAGE" | "REGISTER" | "CONSENT" | "INTERVIEW" | "COMPLETE">("LANGUAGE");
  const [language, setLanguage] = useState<"hi" | "en">("hi");
  const [fullName, setFullName] = useState("Ramesh Sharma");
  const [age, setAge] = useState("52");
  const [sessionId, setSessionId] = useState("");
  
  // Interview state
  const [currentQuestion, setCurrentQuestion] = useState({
    hi: "नमस्ते! आपको आज क्या परेशानी या शारीरिक तकलीफ़ हो रही है?",
    en: "Hello! What is the main health issue or symptom you are facing today?",
    options: ["पेट में दर्द / Stomach Pain", "तेज़ बुखार / High Fever", "सिरदर्द / Severe Headache", "खाँसी-जुकाम / Cough & Cold", "सीने में दर्द / Chest Pain"]
  });
  const [questionIndex, setQuestionIndex] = useState(0);
  const [inputText, setInputText] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [speechStatus, setSpeechStatus] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [redFlagAlert, setRedFlagAlert] = useState(false);

  const recognitionRef = useRef<any>(null);

  // Audio prompt TTS
  const speakText = (text: string) => {
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = language === "hi" ? "hi-IN" : "en-US";
      utterance.rate = 0.95;
      window.speechSynthesis.speak(utterance);
    }
  };

  // Clean up speech synthesis & recognition on unmount
  useEffect(() => {
    return () => {
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort();
        } catch (e) {}
      }
    };
  }, []);

  const handleStartSession = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/sessions/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: fullName,
          age: parseInt(age) || 30,
          language: language
        })
      });
      const data = await res.json();
      setSessionId(data.session_id);
      setStep("CONSENT");
      speakText(language === "hi" ? "कृपया डॉक्टर के साथ जानकारी साझा करने की अनुमति दें" : "Please provide consent to share your clinical information with your doctor");
    } catch (e) {
      // Local fallback for offline demo
      setSessionId("DEMO-SESS-01");
      setStep("CONSENT");
    }
  };

  const handleConsent = () => {
    setStep("INTERVIEW");
    speakText(language === "hi" ? currentQuestion.hi : currentQuestion.en);
  };

  const handleAnswer = async (answerText: string) => {
    const trimmed = answerText.trim();
    if (!trimmed || isLoading) return;

    // Safety Red-Flag emergency triage
    const lower = trimmed.toLowerCase();
    if (lower.includes("chest") || lower.includes("seene") || lower.includes("heart") || lower.includes("dil me dard")) {
      setRedFlagAlert(true);
      speakText(language === "hi" 
        ? "आपकी तकलीफ़ गंभीर हो सकती है। कृपया तुरंत इमरजेंसी डेस्क पर संपर्क करें।" 
        : "Your symptoms indicate potential emergency. Please report to the emergency desk immediately.");
      return;
    }

    setIsLoading(true);
    setSpeechStatus("");

    // Stop listening if active
    if (recognitionRef.current && isListening) {
      try {
        recognitionRef.current.stop();
      } catch (e) {}
      setIsListening(false);
    }

    try {
      const res = await fetch(`http://localhost:8000/api/v1/interviews/${sessionId}/message`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: trimmed, input_modality: "voice_or_touch" })
      });
      const data = await res.json();

      if (data.action === "interview_complete" || questionIndex >= 5) {
        setStep("COMPLETE");
        speakText(language === "hi" 
          ? "आपकी जानकारी दर्ज कर ली गई है। कृपया डॉक्टर केबिन में जाएं।" 
          : "Your clinical intake is complete. Please proceed to the doctor.");
      } else if (data.next_question) {
        setCurrentQuestion(data.next_question);
        setQuestionIndex(prev => prev + 1);
        setInputText("");
        const promptToSpeak = language === "hi" ? data.next_question.hi : data.next_question.en;
        speakText(promptToSpeak);
      }
    } catch (e) {
      // Local mock fallback if server unavailable
      if (questionIndex >= 3) {
        setStep("COMPLETE");
      } else {
        setQuestionIndex(prev => prev + 1);
        setCurrentQuestion({
          hi: "यह तकलीफ़ आपको कितने समय से हो रही है?",
          en: "How long have you been having this symptom?",
          options: ["1-2 दिन से / 1-2 days", "3-5 दिन से / 3-5 days", "1 हफ्ते से ज़्यादा / Over 1 week"]
        });
      }
    } finally {
      setIsLoading(false);
    }
  };

  // Real Web Speech API voice recognition
  const toggleVoice = () => {
    if (isListening) {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch (e) {}
      }
      setIsListening(false);
      setSpeechStatus("");
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setSpeechStatus(language === "hi" 
        ? "⚠️ आपके ब्राउज़र में आवाज़ पहचान उपलब्ध नहीं है। कृपया लिखकर उत्तर दें।" 
        : "⚠️ Voice recognition not supported in this browser. Please type below.");
      return;
    }

    try {
      const recognition = new SpeechRecognition();
      recognitionRef.current = recognition;
      recognition.lang = language === "hi" ? "hi-IN" : "en-IN";
      recognition.continuous = false;
      recognition.interimResults = true;

      recognition.onstart = () => {
        setIsListening(true);
        setSpeechStatus(language === "hi" ? "🎙️ आवाज़ सुनी जा रही है... बोलिए" : "🎙️ Listening... please speak now");
      };

      recognition.onresult = (event: any) => {
        let transcript = "";
        for (let i = 0; i < event.results.length; i++) {
          transcript += event.results[i][0].transcript;
        }
        if (transcript) {
          setInputText(transcript);
        }
      };

      recognition.onerror = (event: any) => {
        console.warn("Speech recognition event:", event.error);
        setIsListening(false);
        if (event.error === "no-speech") {
          setSpeechStatus(language === "hi" ? "कोई आवाज़ नहीं मिली। फिर से बोलें या टाइप करें।" : "No speech detected. Try again or type below.");
        } else {
          setSpeechStatus(language === "hi" ? "माइक तक पहुँच नहीं मिली। कृपया टाइप करें।" : "Microphone unavailable. Please type your message.");
        }
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognition.start();
    } catch (e) {
      console.error("Speech Recognition start error:", e);
      setIsListening(false);
      setSpeechStatus("Could not start microphone.");
    }
  };

  return (
    <div className="kiosk-container">
      <div className="kiosk-header">
        <h1>🏥 MediKiosk</h1>
        <p style={{ color: "var(--text-muted)", fontSize: "1.2rem" }}>
          AI Clinical Intake & History Taking Platform
        </p>
      </div>

      <div className="kiosk-card">
        {step === "LANGUAGE" && (
          <div>
            <h2 style={{ textAlign: "center", marginBottom: "2rem", fontSize: "2rem" }}>
              भाषा चुनें / Select Language
            </h2>
            <button className="big-btn primary" onClick={() => { setLanguage("hi"); setStep("REGISTER"); }}>
              🇮🇳 हिन्दी (Hindi)
            </button>
            <button className="big-btn" onClick={() => { setLanguage("en"); setStep("REGISTER"); }}>
              🌐 English
            </button>
          </div>
        )}

        {step === "REGISTER" && (
          <div>
            <h2 style={{ marginBottom: "1.5rem", fontSize: "1.8rem" }}>
              {language === "hi" ? "मरीज की जानकारी (Patient Details)" : "Patient Identification"}
            </h2>
            <div style={{ marginBottom: "1.5rem" }}>
              <label style={{ display: "block", marginBottom: "0.5rem", fontWeight: 600 }}>
                {language === "hi" ? "पूरा नाम (Full Name)" : "Full Name"}
              </label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                style={{ width: "100%", padding: "1rem", fontSize: "1.2rem", borderRadius: "0.5rem", border: "1px solid var(--border)" }}
              />
            </div>
            <div style={{ marginBottom: "2rem" }}>
              <label style={{ display: "block", marginBottom: "0.5rem", fontWeight: 600 }}>
                {language === "hi" ? "उम्र (Age)" : "Age"}
              </label>
              <input
                type="number"
                value={age}
                onChange={(e) => setAge(e.target.value)}
                style={{ width: "100%", padding: "1rem", fontSize: "1.2rem", borderRadius: "0.5rem", border: "1px solid var(--border)" }}
              />
            </div>
            <button className="big-btn primary" onClick={handleStartSession}>
              {language === "hi" ? "आगे बढ़ें (Continue)" : "Proceed"} <ArrowRight />
            </button>
          </div>
        )}

        {step === "CONSENT" && (
          <div>
            <h2 style={{ marginBottom: "1.5rem", fontSize: "1.8rem", color: "var(--primary)" }}>
              {language === "hi" ? "सहमति और गोपनीयता (Consent & Privacy)" : "Patient Consent"}
            </h2>
            <p style={{ fontSize: "1.2rem", lineHeight: 1.6, marginBottom: "2rem", color: "var(--text-muted)" }}>
              {language === "hi"
                ? "आपकी दी गई स्वास्थ्य जानकारी केवल आपके परामर्श डॉक्टर को संक्षिप्त रूप में दिखाने के लिए उपयोग की जाएगी। यह DPDP Act 2023 के तहत पूर्णतः सुरक्षित है।"
                : "Your health information will be structured securely to assist your consulting doctor. Protected under DPDP Act 2023."}
            </p>
            <button className="big-btn primary" onClick={handleConsent}>
              <CheckCircle /> {language === "hi" ? "मैं सहमत हूँ (I Consent)" : "I Agree & Consent"}
            </button>
          </div>
        )}

        {step === "INTERVIEW" && (
          <div>
            {redFlagAlert ? (
              <div style={{ textAlign: "center", padding: "1rem" }}>
                <AlertTriangle size={64} color="var(--accent-red)" style={{ margin: "0 auto 1rem" }} />
                <h2 style={{ color: "var(--accent-red)", marginBottom: "1rem" }}>
                  ⚠️ Emergency Triage Alert
                </h2>
                <p style={{ fontSize: "1.3rem", marginBottom: "2rem" }}>
                  {language === "hi"
                    ? "आपके लक्षणों को प्राथमिकता जांच की आवश्यकता है। कृपया तुरंत नर्स/इमरजेंसी डेस्क पर संपर्क करें।"
                    : "Your symptoms indicate immediate emergency attention. Please report to the emergency desk."}
                </p>
                <button className="big-btn red-flag" onClick={() => setRedFlagAlert(false)}>
                  Back to Intake
                </button>
              </div>
            ) : (
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
                  <span style={{ fontWeight: 600, color: "var(--primary)", fontSize: "1.1rem" }}>
                    {language === "hi" ? `प्रश्न ${questionIndex + 1} / Clinical Intake` : `Question ${questionIndex + 1} / Clinical Intake`}
                  </span>
                  <button
                    onClick={() => speakText(language === "hi" ? currentQuestion.hi : currentQuestion.en)}
                    style={{ display: "flex", alignItems: "center", gap: "0.5rem", background: "none", border: "none", color: "var(--primary)", cursor: "pointer", fontSize: "1rem", fontWeight: 600 }}
                  >
                    <Volume2 size={24} /> {language === "hi" ? "सवाल सुनें" : "Play Audio"}
                  </button>
                </div>

                <h2 style={{ fontSize: "1.75rem", marginBottom: "1.5rem", lineHeight: 1.4, color: "var(--text-main)" }}>
                  {language === "hi" ? currentQuestion.hi : currentQuestion.en}
                </h2>

                {/* Suggested Quick Option Chips */}
                {currentQuestion.options && currentQuestion.options.length > 0 && (
                  <div>
                    <p style={{ fontSize: "0.95rem", color: "var(--text-muted)", marginBottom: "0.5rem", fontWeight: 600 }}>
                      {language === "hi" ? "त्वरित विकल्प चुनें (Quick Touch Options):" : "Suggested quick options:"}
                    </p>
                    <div className="chips-container">
                      {currentQuestion.options.map((opt, i) => (
                        <button
                          key={i}
                          className="chip-btn"
                          disabled={isLoading}
                          onClick={() => handleAnswer(opt)}
                        >
                          {opt}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Free Text Input & Real Voice Speech Integration */}
                <div style={{ marginTop: "1.5rem" }}>
                  <p style={{ fontSize: "0.95rem", color: "var(--text-muted)", marginBottom: "0.5rem", fontWeight: 600 }}>
                    {language === "hi" ? "या अपनी तकलीफ़ यहाँ लिखकर/बोलकर बताएं:" : "Or type / speak your answer freely:"}
                  </p>

                  <div className="input-container">
                    <input
                      type="text"
                      className="kiosk-text-input"
                      placeholder={language === "hi" ? "यहाँ अपनी तकलीफ़ लिखें या नीचे माइक दबाकर बोलें..." : "Type your symptoms here or tap the mic..."}
                      value={inputText}
                      disabled={isLoading}
                      onChange={(e) => setInputText(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter") {
                          handleAnswer(inputText);
                        }
                      }}
                    />

                    <button
                      className="send-action-btn"
                      disabled={isLoading || !inputText.trim()}
                      onClick={() => handleAnswer(inputText)}
                    >
                      {language === "hi" ? "भेजें" : "Send"} <Send size={20} />
                    </button>
                  </div>

                  {/* Speech status banner */}
                  {speechStatus && (
                    <div className="speech-status-bar">
                      <span>{speechStatus}</span>
                      {isListening && <span style={{ color: "var(--accent-red)", fontWeight: 600 }}>● REC</span>}
                    </div>
                  )}

                  {/* Real Web Speech Voice Button */}
                  <button
                    className={`big-btn voice-btn ${isListening ? "listening" : ""}`}
                    disabled={isLoading}
                    onClick={toggleVoice}
                    style={{ marginTop: "1rem" }}
                  >
                    {isListening ? <MicOff size={28} /> : <Mic size={28} />}
                    {isListening 
                      ? (language === "hi" ? "सुनना बंद करें (Tap to Stop)" : "Stop Listening") 
                      : (language === "hi" ? "बोलकर उत्तर दें (Tap to Speak)" : "Tap to Speak")}
                  </button>
                </div>

                {/* AI Thinking / Processing Loading Box */}
                {isLoading && (
                  <div className="ai-loading-box">
                    <Loader2 size={24} className="animate-spin" />
                    <span>
                      {language === "hi" ? "AI डॉक्टर आपकी जानकारी समझ रहे हैं..." : "AI is analyzing your symptom and preparing next question..."}
                    </span>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {step === "COMPLETE" && (
          <div style={{ textAlign: "center", padding: "2rem" }}>
            <CheckCircle size={80} color="var(--accent-green)" style={{ margin: "0 auto 1.5rem" }} />
            <h2 style={{ fontSize: "2.2rem", color: "var(--accent-green)", marginBottom: "1rem" }}>
              {language === "hi" ? "स्वास्थ्य इतिहास दर्ज हो गया!" : "Intake Completed!"}
            </h2>
            <p style={{ fontSize: "1.3rem", color: "var(--text-muted)", marginBottom: "2.5rem" }}>
              {language === "hi"
                ? "आपकी केस समरी डॉक्टर के डैशबोर्ड पर भेज दी गई है। कृपया डॉक्टर के केबिन में जाएं।"
                : "Your structured clinical history is ready on the doctor's screen. Please proceed to consultation."}
            </p>
            <button className="big-btn primary" onClick={() => { setStep("LANGUAGE"); setQuestionIndex(0); setInputText(""); }}>
              <RefreshCw size={20} /> New Patient Intake / नया मरीज
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
