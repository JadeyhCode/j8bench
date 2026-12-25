// BenchFib.java — 递归斐波那契 (HotSpot JIT)
public class BenchFib {
    static long fib(long n) {
        if (n < 2) return n;
        return fib(n - 1) + fib(n - 2);
    }
    public static void main(String[] a) {
        System.out.println(fib(32));
    }
}
