// BenchSieve.java — 埃拉托斯特尼筛 (byte[] = u8 数组等价物)
public class BenchSieve {
    public static void main(String[] a) {
        int N = 2000000;
        byte[] flags = new byte[N + 1];
        java.util.Arrays.fill(flags, (byte) 1);
        flags[0] = flags[1] = 0;
        int cnt = 0;
        for (int i = 2; i <= N; i++) {
            if (flags[i] == 1) {
                cnt++;
                for (int j = i + i; j <= N; j += i) flags[j] = 0;
            }
        }
        System.out.println(cnt);
    }
}
