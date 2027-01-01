// macOS needs GLFW compiled as Objective-C.
#include "rglfw.c"

// The Mac's own fullscreen. GLFW's changes the resolution of the display instead, which looks blurred.
// `want` is 1 or 0 to go there or back, and -1 to ask. The answer is where the window is before any change.
int MacFullscreen(int want)
{
    NSWindow *window = glfwGetCocoaWindow(glfwGetCurrentContext());
    if (window == nil) return 0;
    int now = ([window styleMask] & NSWindowStyleMaskFullScreen) != 0;
    if (want >= 0 && want != now) [window toggleFullScreen:nil];
    return now;
}
