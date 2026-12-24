/**
 * 감독의 코드를 묶고 그리는 자식 프로세스. worker.mjs만 부르고, 답한 뒤에는 worker가 끝낼 때까지 기다린다.
 * 여기서 먼저 끝나면 남은 브라우저의 부모를 알 수 없기 때문이다.
 */
import * as hyperframes from './hyperframes.mjs';
import * as remotion from './remotion.mjs';
import {plain, requireIsolation} from './shared.mjs';

const ENGINES = {remotion, hyperframes};

if (!process.send) {
  console.error('worker.mjs가 부르는 파일입니다. 직접 실행하지 않습니다.');
  process.exit(1);
}
process.once('disconnect', () => process.exit(1));
process.once('message', async (order) => {
  try {
    await requireIsolation();
    await ENGINES[order.job.engine].draw(order);
    process.send({ok: true});
  } catch (error) {
    process.send({ok: false, text: plain(error?.message ?? error, order.room)});
  }
});
process.send({ready: true});
