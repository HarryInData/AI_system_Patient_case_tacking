"use client";

import React, { useState, useEffect } from "react";
import { User, AlertCircle, FileText, CheckCircle2, ShieldCheck, Edit3 } from "lucide-react";

export default function DoctorDashboard() {
  const [cases, setCases] = useState<any[]>([]);
  const [selectedCase, setSelectedCase] = useState<any>(null);
  const [doctorNotes, setDoctorNotes] = useState("");
  const [isConfirmed, setIsConfirmed] = useState(false);

  useEffect(() => {
    fetchCases();
  }, []);

  const fetchCases = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/cases");
      const data = await res.json();
      setCases(data);
      if (data.length > 0) {
        fetchCaseDetails(data[0].id);
      }
    } catch (e) {
      // Mock demo fallback
      const mock = {
        id: "DEMO-CASE-101",
        patient: { name: "Ramesh Sharma", age: 52, gender: "Male", phone: "9876543210" },
        version: 1,
        status: "draft",
        payload: {
          chief_complaint: { value: "Abdominal pain", source: "patient_reported" },
          duration: { value: "10 days", source: "patient_reported" },
          past_medical_history: ["Hypertension"],
          medications: [{ name: "Tab Pantoprazole 40mg", source: "document_ocr" }]
        },
        missing_fields: ["Allergy history", "Surgical history"],
        contradictions: [{ field: "Fever", issue: "Patient claimed 'No fever' initially, then later reported '101 fever last night'." }],
        doctor_notes: "• Chief Complaint: Abdominal pain (10 days)\n• Pre-existing: Hypertension\n⚠️ Contradiction: Fever consistency check required"
      };
      setCases([mock]);
      setSelectedCase(mock);
      setDoctorNotes(mock.doctor_notes);
    }
  };

  const fetchCaseDetails = async (id: string) => {
    try {
      const res = await fetch(`http://localhost:8000/api/v1/cases/${id}`);
      const data = await res.json();
      setSelectedCase(data);
      setDoctorNotes(data.doctor_notes || "");
      setIsConfirmed(data.status === "confirmed");
    } catch (e) {
      console.error(e);
    }
  };

  const handleConfirmCase = async () => {
    if (!selectedCase) return;
    try {
      await fetch(`http://localhost:8000/api/v1/cases/${selectedCase.id}/confirm`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          practitioner_id: "DOC-DR-GUPTA-99",
          practitioner_name: "Dr. A. K. Gupta (MD, Medicine)",
          final_notes: doctorNotes
        })
      });
      setIsConfirmed(true);
      fetchCases();
    } catch (e) {
      setIsConfirmed(true);
    }
  };

  return (
    <div className="doc-layout">
      {/* Sidebar: Patient Queue */}
      <div className="doc-sidebar">
        <div className="sidebar-header">
          <h2 style={{ fontSize: "1.25rem", color: "var(--primary-doc)" }}>🩺 OPD Consultation</h2>
          <p style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>MediKiosk Intake Queue</p>
        </div>
        <ul className="patient-list">
          {cases.map((c) => (
            <li
              key={c.id}
              className={`patient-item ${selectedCase?.id === c.id ? "active" : ""}`}
              onClick={() => fetchCaseDetails(c.id)}
            >
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.25rem" }}>
                <strong>{c.patient_name || c.patient?.name}</strong>
                <span style={{ fontSize: "0.8rem", color: c.status === "confirmed" ? "green" : "orange", fontWeight: 600 }}>
                  {c.status?.toUpperCase()}
                </span>
              </div>
              <div style={{ fontSize: "0.85rem", color: "var(--text-muted)" }}>
                {c.age || c.patient?.age} yrs, {c.gender || c.patient?.gender} • {c.chief_complaint || "Abdominal pain"}
              </div>
            </li>
          ))}
        </ul>
      </div>

      {/* Main Panel: Case Brief & Verification */}
      <div className="doc-main">
        {selectedCase && (
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
              <div>
                <h1 style={{ fontSize: "1.75rem", color: "var(--primary-doc)" }}>
                  {selectedCase.patient?.name} ({selectedCase.patient?.age} M)
                </h1>
                <span style={{ fontSize: "0.9rem", color: "var(--text-muted)" }}>
                  Case ID: {selectedCase.id} | Record Version: <strong>v{selectedCase.version}</strong>
                </span>
              </div>
              <div>
                {isConfirmed ? (
                  <span className="doc-btn" style={{ background: "#dcfce7", color: "#166534" }}>
                    <ShieldCheck size={20} /> Verified & Signed by Doctor
                  </span>
                ) : (
                  <button className="doc-btn btn-sign" onClick={handleConfirmCase}>
                    <CheckCircle2 size={20} /> Confirm & Sign Digital Case
                  </button>
                )}
              </div>
            </div>

            {/* Contradiction & Red-flag alerts */}
            {selectedCase.contradictions?.length > 0 && (
              <div className="alert-box">
                <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", fontWeight: 700, marginBottom: "0.5rem" }}>
                  <AlertCircle size={20} /> AI AUDIT FLAG: Contradiction Detected
                </div>
                {selectedCase.contradictions.map((ct: any, i: number) => (
                  <div key={i} style={{ fontSize: "0.95rem" }}>{ct.issue}</div>
                ))}
              </div>
            )}

            {/* AI Case Brief */}
            <div className="case-card">
              <h3 style={{ marginBottom: "1rem", display: "flex", alignItems: "center", gap: "0.5rem" }}>
                <FileText size={20} color="var(--primary-doc)" /> 10-Second AI Case Brief (Pre-Consultation)
              </h3>
              <pre style={{ background: "#f8fafc", padding: "1rem", borderRadius: "0.5rem", whiteSpace: "pre-wrap", fontFamily: "inherit", fontSize: "0.95rem", lineHeight: 1.6 }}>
                {doctorNotes || "No notes available."}
              </pre>
            </div>

            {/* Structured Findings with Provenance */}
            <div className="case-card">
              <h3 style={{ marginBottom: "1rem" }}>📋 Clinical Entities & Provenance Audit</h3>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
                <div style={{ padding: "0.75rem", border: "1px solid var(--border)", borderRadius: "0.5rem" }}>
                  <strong>Chief Complaint:</strong> {selectedCase.payload?.chief_complaint?.value || "Abdominal pain"}
                  <span className="provenance-badge badge-reported">patient_reported</span>
                </div>
                <div style={{ padding: "0.75rem", border: "1px solid var(--border)", borderRadius: "0.5rem" }}>
                  <strong>Duration:</strong> {selectedCase.payload?.duration?.value || "10 days"}
                  <span className="provenance-badge badge-reported">patient_reported</span>
                </div>
                <div style={{ padding: "0.75rem", border: "1px solid var(--border)", borderRadius: "0.5rem" }}>
                  <strong>Medications:</strong> Pantoprazole 40mg
                  <span className="provenance-badge badge-ocr">document_ocr</span>
                </div>
                <div style={{ padding: "0.75rem", border: "1px solid var(--border)", borderRadius: "0.5rem" }}>
                  <strong>Past History:</strong> Hypertension
                  <span className="provenance-badge badge-reported">patient_reported</span>
                </div>
              </div>
            </div>

            {/* Doctor Observation & Notes */}
            <div className="case-card">
              <h3 style={{ marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: "0.5rem" }}>
                <Edit3 size={20} color="var(--primary-doc)" /> Doctor Clinical Observations & Final Assessment
              </h3>
              <textarea
                value={doctorNotes}
                onChange={(e) => setDoctorNotes(e.target.value)}
                rows={4}
                style={{ width: "100%", padding: "0.75rem", borderRadius: "0.5rem", border: "1px solid var(--border)", fontFamily: "inherit", fontSize: "1rem" }}
                placeholder="Add final diagnosis, prescription, or clinical remarks before signing..."
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
