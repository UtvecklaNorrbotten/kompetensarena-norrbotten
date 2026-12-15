type PageHeaderProps = {
  eyebrow?: string;
  title: string;
  intro?: string;
};

export function PageHeader({ eyebrow, title, intro }: PageHeaderProps) {
  return (
    <div className="max-w-(--container-prose)">
      {eyebrow && (
        <p className="mb-3 text-sm uppercase tracking-[0.18em] text-ink-muted">
          {eyebrow}
        </p>
      )}
      <h1 className="text-balance text-[2rem] leading-tight md:text-[2.5rem]">{title}</h1>
      {intro && <p className="mt-4 text-lg md:text-xl leading-relaxed text-ink">{intro}</p>}
    </div>
  );
}
