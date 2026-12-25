// BenchLoop.java — 纯算术循环 (HotSpot JIT)
public class BenchLoop {
    public static void main(String[] a) {
        long s = 0;
        for (long i = 1; i <= 50000000L; i++) s += i;
        System.out.println(s);
    }
}
