import { Bot, FileText, MessageSquareText, Server } from "lucide-react";

const milestones = [
  {
    icon: FileText,
    title: "PDF mentors",
    copy: "Upload LinkedIn PDFs and save parsed mentor JSON locally.",
  },
  {
    icon: MessageSquareText,
    title: "Mentor Chat",
    copy: "Send one question and receive non-streaming responses from active mentors.",
  },
  {
    icon: Bot,
    title: "INTERN-View",
    copy: "Run a five-question mock interview with qualitative feedback.",
  },
  {
    icon: Server,
    title: "FastAPI backend",
    copy: "Use the Vite /api proxy to reach the Python server on port 8000.",
  },
];

function App() {
  return (
    <>
      <div className="grain-overlay" />
      <div className="mesh-bg" />
      <main className="relative mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-10 px-6 py-10">
        <section className="glass-default edge-top-highlight card-meantor p-8 md:p-12">
          <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
            <div className="max-w-3xl">
              <p className="type-overline text-brand">FastAPI + React sprint</p>
              <h1 className="type-display-lg gradient-text mt-3">Meantor</h1>
              <p className="type-body-lg mt-5 text-[color:var(--text-secondary)]">
                Upload mentor PDFs, activate up to three voices, and switch
                between mentor chat and a five-question mock interview.
              </p>
            </div>
            <a className="btn-meantor btn-meantor-gradient" href="/api/health">
              Check API
            </a>
          </div>
        </section>

        <section className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {milestones.map((item) => (
            <article
              className="glass-default edge-top-highlight card-meantor p-5"
              key={item.title}
            >
              <item.icon className="mb-5 h-7 w-7 text-brand" aria-hidden />
              <h2 className="type-heading-sm">{item.title}</h2>
              <p className="type-body-sm mt-3 text-[color:var(--text-secondary)]">
                {item.copy}
              </p>
            </article>
          ))}
        </section>
      </main>
    </>
  );
}

export default App;
