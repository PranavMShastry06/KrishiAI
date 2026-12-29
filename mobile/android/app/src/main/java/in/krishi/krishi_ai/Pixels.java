package in.krishi.krishi_ai;



/** RGB preprocessing shared by Android and the laptop parity harness. */
public final class Pixels {
    static final int N = 224;
    private static final float[] MEAN = {.485f,.456f,.406f}, STD = {.229f,.224f,.225f};

    // Pillow's separable antialiased bilinear filter rounds to 8 bits after each pass.
    static int[] resize(int[] src, int width, int height, boolean vertical) {
        int[] dst = new int[height*N];
        double scale = (double)width/N, radius = Math.max(scale,1);
        for (int x=0; x<N; x++) {
            double center = (x+.5)*scale;
            int start=Math.max(0,(int)(center-radius+.5));
            int end=Math.min(width,(int)(center+radius+.5));
            double[] weights=new double[end-start];
            double sum=0;
            for(int i=start; i<end; i++) {
                weights[i-start]=Math.max(0,1-Math.abs((i+.5-center)/radius));
                sum+=weights[i-start];
            }
            int[] fixed=new int[weights.length];
            for(int i=0;i<fixed.length;i++) fixed[i]=(int)(weights[i]/sum*(1<<22)+.5);
            for(int y=0;y<height;y++) {
                int r=1<<21,g=r,b=r;
                for(int i=0;i<fixed.length;i++) {
                    // Stride down a column for a vertical pass without copying the full image.
                    int c=src[vertical ? (start+i)*height+y : y*width+start+i], w=fixed[i];
                    r+=((c>>16)&255)*w;
                    g+=((c>>8)&255)*w;
                    b+=(c&255)*w;
                }
                dst[x*height+y]=((r>>22)<<16)|((g>>22)<<8)|(b>>22);
            }
        }
        return dst;
    }

    private static int[] transpose(int[] input, int width, int height) {
        int[] result = new int[input.length];
        for (int y=0;y<height;y++)
            for (int x=0;x<width;x++) result[x*height+y]=input[y*width+x];
        return result;
    }

    public static float[] tensor(int[] rgb, int width, int height) {
        // Pillow 13 chooses the shorter intermediate pass for tall source images.
        boolean vertical=height>N && height-N>2*(width-N);
        int[] square=vertical
            ? transpose(resize(resize(rgb,height,width,true),width,N,false),N,N)
            : resize(resize(rgb,width,height,false),height,N,false);
        float[] result=new float[3*N*N];
        for(int channel=0;channel<3;channel++)
            for(int i=0;i<square.length;i++) {
                int value=(square[i]>>(16-8*channel))&255;
                result[channel*N*N+i]=(value/255f-MEAN[channel])/STD[channel];
            }
        return result;
    }

    // Same 60 outer pixels and integer cutoffs as ml.tea_photo.plain_backing.
    public static boolean plainBacking(int[] rgb, int width, int height) {
        int light = 0;
        for (int i=0; i<16; i++) for (int j=0; j<16; j++) {
            if (i!=0 && i!=15 && j!=0 && j!=15) continue;
            int c = rgb[((2*j+1)*height/32)*width + (2*i+1)*width/32];
            int r=(c>>16)&255, g=(c>>8)&255, b=c&255;
            int min=Math.min(r,Math.min(g,b)), max=Math.max(r,Math.max(g,b));
            if (min>=135 && max-min<=50) light++;
        }
        return light>=45;
    }

    public static boolean usable(int[] rgb, int width, int height) {
        if(Math.min(width,height)<64) return false;
        long sum=0,squares=0;
        for(int c:rgb) {
            int grey=(19595*((c>>16)&255)+38470*((c>>8)&255)+7471*(c&255)+32768)>>16;
            sum+=grey;
            squares+=grey*grey;
        }
        double mean=(double)sum/rgb.length;
        return (double)squares/rgb.length-mean*mean>=16;
    }
}
