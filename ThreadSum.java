// ThreadSum.java — 多线程吞吐对照：N 线程各累加 10M（与 bench_threads.j8 相同工作量）
// 用法: java ThreadSum <threads>
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

public class ThreadSum {
    public static void main(String[] a) throws Exception {
        int n = Integer.parseInt(a[0]);
        ExecutorService pool = Executors.newFixedThreadPool(n);
        AtomicLong total = new AtomicLong();
        CountDownLatch done = new CountDownLatch(n);
        for (int t = 0; t < n; t++) {
            pool.submit(() -> {
                long s = 0;
                for (long i = 1; i <= 10000000L; i++) s += i;
                total.addAndGet(s);
                done.countDown();
            });
        }
        done.await();
        pool.shutdown();
        System.out.println(total.get());
    }
}
