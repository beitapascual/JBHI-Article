import imageData from './assets.json';
import tableData from './tables.json';
import study from './study.json';
import responseCaptions from './response-captions.json';

type Asset = {
  file: string;
  width: number;
  height: number;
  previewWidth: number;
  previewHeight: number;
  source?: string;
};
type Table = {
  file: string;
  source: string;
  heading?: string[];
  rows?: (string | number | null)[][];
};
type CaptionPart = string | { math: string };

type Figure = {
  title: string;
  caption: CaptionPart[];
  fallback?: string;
  asset?: Asset;
};

export const assets: Record<string, Asset> = imageData;
export const tables: Record<string, Table> = tableData;
const bands = ['theta (4–8 Hz)', 'alpha (8–13 Hz)', 'low beta (13–20 Hz)', 'high beta (20–30 Hz)', 'gamma (30–60 Hz)'];
const colors = 'Class 1 is green, Class 2 pale green, Class 3 orange and Class 4 pink. Class 1–Class 4 denote successive quarters of each participant’s estimated span.';
const captions: Record<string, CaptionPart[]> = responseCaptions;
const figures: Record<string, Figure> = {
  f1: { title: 'The Corsi Block-Tapping task', caption: ['Snapshot of the digital Corsi Block-Tapping Test. The sequence proceeds from encoding of successive illuminated blocks to a short retention period and then to a response phase, when participants reproduce the order. Only stimulus-aligned encoding epochs entered the main EEG analysis.'] },
  f2: { title: 'Relative versus absolute class assignment', caption: ['Illustrative Corsi span S = 8 with absolute sequence lengths L = 2–8. The proposed method (P, upper row for each L) uses four capacity-normalized classes across serial positions. The conventional method (C, lower rows) uses one length-based class per sequence, with grayscale indicating the sequence-length class. ' + colors] },
  f3: { title: 'Shannon graph complexity in the older-adult cohort', caption: captions.f3 },
  f4: { title: 'Shannon graph complexity in the young-adult cohort', caption: captions.f4 },
  f5: { title: 'Graph-metric overview in the older-adult cohort', caption: captions.f5 },
  f6: { title: 'Graph-metric overview in the young-adult cohort', caption: captions.f6 },
  s14: { title: 'Bootstrap stability of theta-band AEC · Older-adult cohort', caption: captions.s14 },
  s15: { title: 'Shannon complexity before and after ICA · Older-adult cohort', caption: captions.s15 },
  s16: { title: 'Shannon complexity effect sizes before and after ICA · Older-adult cohort', caption: captions.s16 }
};

for (const [index, metric] of ['Node strength', 'Characteristic path length', 'Clustering coefficient', 'Weighted modularity'].entries()) {
  for (const [position, cohort] of [study.cohortLabels.older, study.cohortLabels.young].entries()) {
    const key = 's' + (2 * index + position + 1);
    figures[key] = {
      title: metric + ' · ' + cohort,
      caption: captions[key],
      fallback: index < 3 ? 'f' + (position + 5) : undefined
    };
  }
}

for (const [index, band] of bands.entries()) {
  const key = 's' + (index + 9);
  figures[key] = {
    title: 'Sequence length at fixed serial position k · ' + band + ' · Older-adult cohort',
    caption: captions[key]
  };
}

for (const [key, figure] of Object.entries(figures)) figure.asset = assets[key];

export const tableNotes: Record<string, { title: string; caption: string }> = {
  'table-s1': { title: 'Epoch counts per participant, class and sequence length · Older-adult cohort', caption: 'Total encoding epochs before artifact rejection, for the four classes Class 1–Class 4. Each group of columns is one sequence length L. Counts exclude items with k > S.' },
  'table-s2': { title: 'Epoch counts per participant, class and sequence length · Young-adult cohort', caption: 'Total encoding epochs before artifact rejection, for the four classes Class 1–Class 4. Each group of columns is one sequence length L. Counts exclude items with k > S.' },
  'table-s3': { title: 'Epoch counts by class and sequence length · Older-adult cohort', caption: 'Sums across participants in Table S1. Each row is a sequence length L and each column is a relative class.' },
  'table-s4': { title: 'Epoch counts by class and sequence length · Young-adult cohort', caption: 'Sums across participants in Table S2. Each row is a sequence length L and each column is a relative class.' },
  'table-s5': { title: 'Epoch rejection before and after ICA · Older-adult cohort', caption: 'Older-adult cohort. Rates are rejected epochs divided by initially eligible epochs per participant and class. The table shows unweighted mean ± sample SD across 60 paired participants. The workbook includes all participant-level records.' },
  'table-s6': { title: 'ICLabel ocular and muscular components · Older-adult cohort', caption: 'Records from the older-adult cohort. Eye and Muscle components met the corresponding probability threshold of 0.80. Totals describe classifications and removals. An EEG recording may contain distinct components from both categories. The workbook also includes component-count distributions and individual recording details.' },
  'table-s7': { title: 'Trial outcome by relative class in both cohorts.', caption: 'Counts include encoding epochs that passed artifact rejection. The percentage is the share of those epochs from successful trials within each cohort and class.' },
  'ica-contrasts': { title: 'Complete ICA contrast statistics', caption: 'Six pairwise contrasts across five frequency bands and both regions. Includes r and adjusted p for each pipeline.' }
};

export { figures };
export const base = import.meta.env.BASE_URL.replace(/\/$/, '');
export const route = (path = '') => base + '/' + path;
export const science = (file: string) => route('science/' + file);
export const original = (path: string) => study.repository + '/blob/' + study.revision + '/' + path.split('/').map(encodeURIComponent).join('/');
export const figureLabel = (key: string) => 'Figure ' + (key[0] === 'f' ? key.slice(1) : key.toUpperCase());
export const tableLabel = (key: string) => 'Table ' + key.slice('table-'.length).toUpperCase();
