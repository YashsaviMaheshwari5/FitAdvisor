import React from 'react';

export default function ScheduleCard({ day, index, onJumpToDay }) {
  return (
    <div className="schedule-card">
      <div className="eyebrow">{day.day}</div>
      <h3>Focus: {day.focus}</h3>
      <p className="prescription">
        <strong>Prescription:</strong> {day.prescription}
      </p>

      {day.part_counts && (
        <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginBottom: '10px' }}>
          {Object.entries(day.part_counts).map(([part, count]) => (
            <span
              key={part}
              style={{
                fontSize: '11px',
                padding: '2px 7px',
                background: 'rgba(145, 186, 255, 0.12)',
                color: 'var(--accent)',
                borderRadius: '4px',
                fontWeight: 600,
              }}
            >
              {part}: {count} {count === 1 ? 'ex' : 'exs'}
            </span>
          ))}
        </div>
      )}

      {day.exercises && day.exercises.length > 0 && (
        <ul>
          {day.exercises.map((ex, i) => (
            <li key={i}>
              <strong>{ex.Title}</strong> — {ex.Sets} sets × {ex.Reps} (
              {ex.DisplayEquipment || ex.Equipment})
            </li>
          ))}
        </ul>
      )}

      {day.exercises && day.exercises.length > 0 && (
        <button
          type="button"
          onClick={() => onJumpToDay(index + 1)}
          className="btn btn-secondary btn-sm day-jump-btn"
          style={{ cursor: 'pointer', border: '1px solid var(--border)' }}
        >
          View {day.day} Exercises &darr;
        </button>
      )}
    </div>
  );
}
