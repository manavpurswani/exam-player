import { MotionConfig } from 'framer-motion';
import { lazy, Suspense, useEffect, useState } from 'react';
import { usePrefs } from './lib/prefs';
import { ScreenOverlays } from './ui/Overlays';
import { fromShareCode, type Loaded } from './lib/files';
import { href, useRoute } from './lib/router';
import { Home } from './pages/Home';
import { Privacy, Terms, YourData } from './pages/Legal';
import { Library, openLoaded } from './pages/Library';
import { PackOverview, Start } from './pages/Start';

// Heavier screens load on demand so the home page and library open fast.
const ExamRunner = lazy(() => import('./exam/ExamRunner').then((m) => ({ default: m.ExamRunner })));
const Results = lazy(() => import('./pages/Results').then((m) => ({ default: m.Results })));
const History = lazy(() => import('./pages/History').then((m) => ({ default: m.History })));
const Teach = lazy(() => import('./teacher/Teach').then((m) => ({ default: m.Teach })));
const Editor = lazy(() => import('./teacher/Editor').then((m) => ({ default: m.Editor })));
const AssignmentView = lazy(() => import('./teacher/AssignmentView').then((m) => ({ default: m.AssignmentView })));
import { Empty, LinkButton, Page, Skeleton } from './ui/kit';

/** #/s/<code>: a pack or assignment carried inside the link itself. */
function Shared({ code }: { code: string }) {
  const [state, setState] = useState<Loaded | Error | null>(null);
  useEffect(() => {
    try {
      const l = fromShareCode(code);
      if (l.kind === 'result') openLoaded(l);
      else setState(l);
    } catch (e) {
      setState(e as Error);
    }
  }, [code]);
  if (!state) return <Page><Skeleton className="h-80" /></Page>;
  if (state instanceof Error)
    return (
      <Page>
        <Empty title="This link couldn't be opened.">
          <p>{state.message}</p>
          <LinkButton to={href('library')} className="mt-3">Go to the library</LinkButton>
        </Empty>
      </Page>
    );
  return (
    <Page wide>
      {state.kind === 'assignment' ? <PackOverview pack={state.assignment.pack} assignment={state.assignment.meta} /> : state.kind === 'pack' ? <PackOverview pack={state.pack} /> : null}
    </Page>
  );
}

export function App() {
  const prefs = usePrefs();
  return (
    <MotionConfig reducedMotion={prefs.motion === 'reduce' ? 'always' : 'user'}>
      <Suspense fallback={<div className="mx-auto max-w-4xl space-y-4 p-10"><Skeleton className="h-12 w-2/3" /><Skeleton className="h-64" /></div>}>
        <Routes />
      </Suspense>
      <ScreenOverlays />
    </MotionConfig>
  );
}

function Routes() {
  const route = useRoute();
  const [a, b, c] = route;
  useEffect(() => {
    const titles: Record<string, string> = { library: 'Library', history: 'My exams', teach: 'Teach', privacy: 'Privacy', terms: 'Terms', data: 'Your data', results: 'Results' };
    document.title = a && titles[a] ? `${titles[a]} · Exam Player` : 'Exam Player: sit an on-screen exam, anywhere';
  }, [a]);

  switch (a) {
    case undefined:
      return <Home />;
    case 'library':
      return <Library />;
    case 'pack':
      return <Start id={b} />;
    case 's':
      return <Shared code={route.slice(1).join('/')} />;
    case 'exam':
      return <ExamRunner id={b} />;
    case 'results':
      return <Results id={b} />;
    case 'history':
      return <History />;
    case 'teach':
      if (b === 'edit') return <Editor id={c ?? 'new'} />;
      if (b === 'a' && c) return <AssignmentView id={c} />;
      return <Teach />;
    case 'privacy':
      return <Privacy />;
    case 'terms':
      return <Terms />;
    case 'data':
      return <YourData />;
    default:
      return (
        <Page>
          <Empty title="Page not found.">
            <LinkButton to={href()} className="mt-3">Home</LinkButton>
          </Empty>
        </Page>
      );
  }
}
