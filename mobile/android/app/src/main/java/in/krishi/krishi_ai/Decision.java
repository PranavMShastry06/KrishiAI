package in.krishi.krishi_ai;

/** Android and the host parity harness use the same rejection order. */
public final class Decision {
    public static final int UNFAMILIAR = -1, LOW_SCORE = -2;

    public static int select(float[] scores, float similarity, double minimum, double threshold) {
        if (scores.length == 0 || !Float.isFinite(similarity) ||
                !(minimum >= -1 && minimum <= 1 && threshold > 0 && threshold <= 1))
            throw new IllegalArgumentException("Invalid model output or gates");
        int best = 0;
        for (int i = 0; i < scores.length; i++) {
            if (!(scores[i] >= 0 && scores[i] <= 1))
                throw new IllegalArgumentException("Invalid score");
            if (scores[i] > scores[best]) best = i;
        }
        // A high score outside the reviewed feature space is still unsafe to display.
        if (similarity < minimum) return UNFAMILIAR;
        return scores[best] < threshold ? LOW_SCORE : best;
    }
}
