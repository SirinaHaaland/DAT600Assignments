using System.Diagnostics;

class Program
{
    static void Merge(int[] arr, int left, int mid, int right)
    {
        int n1 = mid - left + 1;
        int n2 = right - mid;

        int[] L = new int[n1];
        int[] R = new int[n2];

        Array.Copy(arr, left, L, 0, n1);
        Array.Copy(arr, mid + 1, R, 0, n2);

        int i = 0, j = 0, k = left;

        while (i < n1 && j < n2)
        {
            if (L[i] <= R[j]) arr[k++] = L[i++];
            else arr[k++] = R[j++];
        }

        while (i < n1) arr[k++] = L[i++];
        while (j < n2) arr[k++] = R[j++];
    }

    static void MergeSort(int[] arr, int left, int right)
    {
        if (left >= right) return;
        int mid = left + (right - left) / 2;
        MergeSort(arr, left, mid);
        MergeSort(arr, mid + 1, right);
        Merge(arr, left, mid, right);
    }

    static double TimeMergeSort(int n, int repeats)
    {
        Random rng = new Random();
        double totalSeconds = 0.0;

        for (int r = 0; r < repeats; r++)
        {
            int[] arr = new int[n];
            for (int i = 0; i < n; i++) arr[i] = rng.Next();

            Stopwatch sw = Stopwatch.StartNew();
            MergeSort(arr, 0, n - 1);
            sw.Stop();

            totalSeconds += sw.Elapsed.TotalSeconds;
        }

        return totalSeconds / repeats;
    }

    static void Main()
    {
        int[] ns = { 500, 1000, 2000, 4000, 8000, 10000 };
        int repeats = 5;

        // IMPORTANT: output path relative to where you run it from.
        // We'll run from DAT600, so this goes into DAT600/Plots/
        string outPath = Path.Combine("Plots", "csharp_times.csv");

        using (var writer = new StreamWriter(outPath))
        {
            writer.WriteLine("n,csharp_seconds");

            foreach (int n in ns)
            {
                double avg = TimeMergeSort(n, repeats);
                Console.WriteLine($"C#: n={n}, avg={avg:F6} seconds");
                writer.WriteLine($"{n},{avg}");
            }
        }

        Console.WriteLine($"Saved: {outPath}");
    }
}
