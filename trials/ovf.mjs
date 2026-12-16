import { chromium } from 'playwright-core';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const m = await b.newPage({ viewport: { width: 1360, height: 900 } });
await m.goto('http://127.0.0.1:8813/', { waitUntil: 'load' }); await m.waitForTimeout(800);
await m.locator('#r01').scrollIntoViewIfNeeded(); await m.waitForTimeout(500); await m.screenshot({ path: '../screenshots/final-cards.png' });
await m.locator('#rounds').scrollIntoViewIfNeeded(); await m.waitForTimeout(300); await m.screenshot({ path: '../screenshots/final-rounds.png' });
await b.close();