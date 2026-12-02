import { createApp } from './src/app.js';
import { config } from './src/config/index.js';

const app = createApp();

app.listen(config.port, () => {
  console.log(`RevizPro API running on http://localhost:${config.port}`);
});
