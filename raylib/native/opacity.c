#include "raylib.h"
#include "external/stb_image.h"
#define GLFW_INCLUDE_NONE
#include "GLFW/glfw3.h"

#ifdef __GLIBC__
#include <malloc.h>
#endif

// With a heap for every thread that cuts pictures, Linux kept half a gigabyte and more of them after a match. Two are enough.
void FewHeaps(void)
{
#ifdef __GLIBC__
    mallopt(M_ARENA_MAX, 2);
#endif
}

// A game that a robot plays keeps what it copies to itself. Many of them run beside a person, and the clipboard is that person's.
static char kept[4096];
static int keeps = 0;

void KeepClipboard(void) { keeps = 1; }

void CopyText(const char *text)
{
    if (!keeps) { SetClipboardText(text); return; }
    int n = 0;
    while (text && text[n] && n < (int)sizeof(kept) - 1) { kept[n] = text[n]; n++; }
    kept[n] = 0;
}

const char *CopiedText(void) { return keeps ? kept : GetClipboardText(); }

// The colours of a JPEG, opaque. For four channels stb has a quick way, but raylib asks it for three.
Image LoadJpeg(const char *file)
{
    Image image = { 0 };
    int size = 0, channels = 0;
    unsigned char *data = LoadFileData(file, &size);
    if (!data) return image;
    image.data = stbi_load_from_memory(data, size, &image.width, &image.height, &channels, 4);
    UnloadFileData(data);
    if (!image.data) return (Image){ 0 };
    image.mipmaps = 1;
    image.format = PIXELFORMAT_UNCOMPRESSED_R8G8B8A8;
    return image;
}

// Gives a picture its opacity from a grey one of the same size. Blood can't pass a picture to change.
Image ImageWithOpacity(Image image, Image opacity)
{
    if (image.format == PIXELFORMAT_UNCOMPRESSED_R8G8B8A8 && opacity.format == PIXELFORMAT_UNCOMPRESSED_GRAYSCALE
        && image.width == opacity.width && image.height == opacity.height)
    {
        unsigned char *to = image.data, *grey = opacity.data;
        for (int i = 0; i < image.width*image.height; i++) to[i*4 + 3] = grey[i];
    }
    else ImageAlphaMask(&image, opacity);
    return image;
}

// The picture as red, green, blue and opacity (or as grey), and at half its size if asked. Clear pixels don't count
// for the colour, or edges would go dark.
Image ImageFitted(Image image, int format, int half)
{
    ImageFormat(&image, format);
    if (!half || !image.data) return image;
    int parts = (format == PIXELFORMAT_UNCOMPRESSED_GRAYSCALE)? 1 : 4, w = image.width/2, h = image.height/2, next = image.width*parts;
    // It never writes past what it has read.
    unsigned char *to = image.data;
    for (int y = 0; y < h; y++)
    {
        const unsigned char *a = (unsigned char *)image.data + y*2*next, *b = a + next;
        for (int x = 0; x < w; x++, a += 2*parts, b += 2*parts, to += parts)
        {
            if (parts == 1) { to[0] = (a[0] + a[1] + b[0] + b[1])/4; continue; }
            unsigned int p = a[3], q = a[7], r = b[3], s = b[7], sum = p + q + r + s, color[3] = { 0 };
            if (sum) for (int n = 0; n < 3; n++) color[n] = (a[n]*p + a[n + 4]*q + b[n]*r + b[n + 4]*s)/sum;
            to[0] = color[0]; to[1] = color[1]; to[2] = color[2]; to[3] = sum/4;
        }
    }
    image.width = w;
    image.height = h;
    return image;
}

// The window's icon from a square part of a picture, in every size a title bar or task bar asks for, so none is blurred.
void SetWindowIconFrom(Image image, Rectangle part)
{
    static const int sizes[] = { 256, 128, 64, 48, 32, 24, 16 };
    enum { COUNT = sizeof(sizes)/sizeof(sizes[0]) };
    Image icons[COUNT];
    for (int i = 0; i < COUNT; i++)
    {
        icons[i] = ImageFromImage(image, part);
        ImageFormat(&icons[i], PIXELFORMAT_UNCOMPRESSED_R8G8B8A8);
        ImageResize(&icons[i], sizes[i], sizes[i]);
    }
    SetWindowIcons(icons, COUNT);
    for (int i = 0; i < COUNT; i++) UnloadImage(icons[i]);
}

// Gives a window this size, or less where the free part of its screen is smaller, and brings it wholly into that part,
// so that its title bar can be seen and taken hold of.
void FitWindow(int width, int height)
{
    GLFWwindow *window = glfwGetCurrentContext();
    int count = 0, screen = GetCurrentMonitor(), x = 0, y = 0, w = 0, h = 0, left = 0, top = 0, right = 0, bottom = 0;
    GLFWmonitor **screens = glfwGetMonitors(&count);
    if (!window || screen < 0 || screen >= count) return;
    glfwGetMonitorWorkarea(screens[screen], &x, &y, &w, &h);
    glfwGetWindowFrameSize(window, &left, &top, &right, &bottom);
    x += left; y += top; w -= left + right; h -= top + bottom;
    if (w <= 0 || h <= 0) return;
    if (width > w) width = w;
    if (height > h) height = h;
    Vector2 at = GetWindowPosition();
    // Not raylib's own SetWindowSize: it takes the size for one without display scaling, and nobody corrects that when
    // the window has this size already.
    glfwSetWindowSize(window, width, height);
    // One that is there already stays where it is.
    if (at.x < x || at.y < y || at.x + width > x + w || at.y + height > y + h) SetWindowPosition(x + (w - width)/2, y + (h - height)/2);
}

// Waits until the graphics chip has drawn everything, so that a frame can be timed.
void FinishDrawing(void)
{
    static void (*finish)(void) = 0;
    if (!finish) finish = (void (*)(void))glfwGetProcAddress("glFinish");
    if (finish) finish();
}
