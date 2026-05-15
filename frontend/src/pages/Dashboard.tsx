import { useCallback, useEffect, useRef, useState } from "react";
import { Loader2, Upload } from "lucide-react";
import { MentorCard } from "@/components/MentorCard";
import { deleteMentor, getMentors, uploadPDF } from "@/lib/api";
import type { Mentor } from "@/lib/types";

const MAX_ACTIVE = 3;

interface DashboardProps {
  mentors: Mentor[];
  setMentors: React.Dispatch<React.SetStateAction<Mentor[]>>;
  activeMentorIds: string[];
  setActiveMentorIds: React.Dispatch<React.SetStateAction<string[]>>;
  onEnterSession: () => void;
}

export function Dashboard({
  mentors,
  setMentors,
  activeMentorIds,
  setActiveMentorIds,
  onEnterSession,
}: DashboardProps) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const fetchMentors = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const { mentors: list } = await getMentors();
      setMentors(list);
    } catch (err) {
      setLoadError(err instanceof Error ? err.message : "Failed to load mentors");
    } finally {
      setLoading(false);
    }
  }, [setMentors]);

  useEffect(() => {
    void fetchMentors();
  }, [fetchMentors]);

  const handleToggle = (id: string, next: boolean) => {
    if (next) {
      if (activeMentorIds.length >= MAX_ACTIVE) return;
      setActiveMentorIds((prev) => [...prev, id]);
    } else {
      setActiveMentorIds((prev) => prev.filter((x) => x !== id));
    }
  };

  const handleUpload = async (file: File) => {
    setUploading(true);
    setUploadError(null);
    try {
      const { mentor } = await uploadPDF(file);
      setMentors((prev) => [mentor, ...prev]);
    } catch (err) {
      setUploadError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const handleDelete = async (id: string) => {
    const mentor = mentors.find((m) => m.id === id);
    if (!mentor) return;
    if (!window.confirm(`Delete ${mentor.name}?`)) return;

    setDeletingId(id);
    setDeleteError(null);
    try {
      await deleteMentor(id);
      setMentors((prev) => prev.filter((m) => m.id !== id));
      setActiveMentorIds((prev) => prev.filter((x) => x !== id));
    } catch (err) {
      setDeleteError(err instanceof Error ? err.message : "Delete failed");
    } finally {
      setDeletingId(null);
    }
  };

  const canActivateMore = activeMentorIds.length < MAX_ACTIVE;

  return (
    <main className="relative mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-8 px-6 py-10">
      <section className="glass-default edge-top-highlight card-meantor p-8 md:p-10">
        <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
          <div className="max-w-2xl">
            <p className="type-overline text-brand">Your mentor board</p>
            <h1 className="type-display-lg gradient-text mt-2">Mentor.me</h1>
            <p className="type-body-lg mt-4 text-[color:var(--text-secondary)]">
              Upload LinkedIn PDFs, activate up to three voices, then enter session for chat and mock
              interviews.
            </p>
          </div>
          <div className="flex flex-col items-stretch gap-3 sm:flex-row sm:items-center">
            <input
              ref={fileRef}
              type="file"
              accept="application/pdf"
              className="sr-only"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) void handleUpload(file);
              }}
            />
            <button
              type="button"
              className="btn-meantor btn-meantor-gradient inline-flex items-center justify-center gap-2"
              disabled={uploading}
              onClick={() => fileRef.current?.click()}
            >
              {uploading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Parsing PDF…
                </>
              ) : (
                <>
                  <Upload className="h-4 w-4" />
                  Upload Mentor
                </>
              )}
            </button>
            <div className="flex flex-col items-stretch gap-1 sm:items-end">
              <p className="type-caption text-center text-[color:var(--text-muted)] sm:text-right">
                {activeMentorIds.length}/3 active
              </p>
              <button
                type="button"
                className="btn-meantor btn-meantor-primary"
                disabled={activeMentorIds.length === 0}
                onClick={onEnterSession}
              >
                Enter Session →
              </button>
            </div>
          </div>
        </div>
        {uploadError && (
          <p className="type-body-sm mt-4 text-[color:var(--signal-error)]">{uploadError}</p>
        )}
        {deleteError && (
          <p className="type-body-sm mt-4 text-[color:var(--signal-error)]">{deleteError}</p>
        )}
      </section>

      {loading ? (
        <div className="flex items-center justify-center gap-2 py-16 text-[color:var(--text-secondary)]">
          <Loader2 className="h-5 w-5 animate-spin" />
          <span className="type-body-md">Loading mentors…</span>
        </div>
      ) : loadError ? (
        <div className="glass-default card-meantor p-6 text-center">
          <p className="type-body-md text-[color:var(--signal-error)]">{loadError}</p>
          <button type="button" className="btn-meantor btn-meantor-secondary mt-4" onClick={() => void fetchMentors()}>
            Retry
          </button>
        </div>
      ) : mentors.length === 0 ? (
        <div className="glass-default edge-top-highlight card-meantor p-12 text-center">
          <p className="type-heading-sm">No mentors yet</p>
          <p className="type-body-md mt-2 text-[color:var(--text-secondary)]">
            Upload a LinkedIn PDF to create your first mentor card.
          </p>
        </div>
      ) : (
        <section className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {mentors.map((mentor) => (
            <MentorCard
              key={mentor.id}
              mentor={mentor}
              isActive={activeMentorIds.includes(mentor.id)}
              canActivate={canActivateMore}
              onToggle={handleToggle}
              onDelete={handleDelete}
              deleting={deletingId === mentor.id}
            />
          ))}
        </section>
      )}
    </main>
  );
}
