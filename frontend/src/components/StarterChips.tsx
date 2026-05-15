interface StarterChipsProps {
  chips: string[];
  disabled?: boolean;
  onSelect: (text: string) => void;
}

export function StarterChips({ chips, disabled, onSelect }: StarterChipsProps) {
  if (chips.length === 0) return null;

  return (
    <div className="flex flex-wrap gap-2">
      {chips.slice(0, 2).map((chip) => (
        <button
          key={chip}
          type="button"
          disabled={disabled}
          className="badge-meantor badge-meantor-outline cursor-pointer transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
          onClick={() => onSelect(chip)}
        >
          {chip}
        </button>
      ))}
    </div>
  );
}
