"use client";

import { useRef } from "react";

const sections = [
  { id: "schedule", label: "当日の行程" },
  { id: "cost", label: "費用" },
  { id: "travel-info", label: "交通・駐車場" },
];

export default function SectionNavigation() {
  const dropdown = useRef<HTMLDetailsElement>(null);
  const summary = useRef<HTMLElement>(null);

  return (
    <nav aria-label="しおり内の案内" className="section-navigation">
      <details
        ref={dropdown}
        onKeyDown={(event) => {
          if (event.key === "Escape" && event.currentTarget.open) {
            event.preventDefault();
            event.currentTarget.open = false;
            summary.current?.focus({ preventScroll: true });
          }
        }}
      >
        <summary ref={summary}>項目へ移動</summary>
        <ul>
          {sections.map(({ id, label }) => (
            <li key={id}>
              <a
                href={`#${id}`}
                onClick={(event) => {
                  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
                  if (dropdown.current) dropdown.current.open = false;
                  document.getElementById(id)?.focus({ preventScroll: true });
                }}
              >
                {label}
              </a>
            </li>
          ))}
        </ul>
      </details>
    </nav>
  );
}
