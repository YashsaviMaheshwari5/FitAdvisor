import React from 'react';

export default function MealCard({ meal, dietType }) {
  const isVeg = dietType === 'veg';
  const items = isVeg ? meal.veg : meal.non_veg;

  return (
    <div className="meal-card">
      <div className="meal-time-col">
        <div className="meal-icon-badge">{meal.icon}</div>
        <span className="time-green-pill">{meal.time_badge}</span>
      </div>

      <div className="meal-details-col">
        <div className="meal-title-row">
          <h3>{meal.meal_name}</h3>
          <span className="purpose-dark-pill">{meal.purpose_badge}</span>
        </div>

        <ul className="meal-items-list">
          {items &&
            items.map((item, i) => (
              <li key={i}>
                <span className="bullet-check">✓</span>
                <span>{item}</span>
              </li>
            ))}
        </ul>

        <div className="meal-footer">
          <span className="meal-macro-pill">
            {meal.calories} &bull; {meal.protein} Protein
          </span>
          {meal.goal_tip && (
            <p className="meal-tip-text">
              💡 <em>{meal.goal_tip}</em>
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
