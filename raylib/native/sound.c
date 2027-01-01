#include "raylib.h"
#include <stdatomic.h>
#include <stddef.h>
#include <math.h>

// Sound that doesn't depend on frames. A thread keeps the music filled, because on Windows no frame comes while the
// window is dragged or leaves the whole screen. And what is heard goes on and off together, in the sound's own thread.

#if defined(_WIN32)
    // Only what is used, because windows.h has names of raylib's.
    #define WIN32_LEAN_AND_MEAN
    #define NOGDI
    #define NOUSER
    #include <windows.h>
    static SRWLOCK lock = SRWLOCK_INIT;
    static HANDLE keeper;
    static void Lock(void) { AcquireSRWLockExclusive(&lock); }
    static void Unlock(void) { ReleaseSRWLockExclusive(&lock); }
    static void Rest(void) { Sleep(30); }
#else
    #include <pthread.h>
    #include <time.h>
    static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
    static pthread_t keeper;
    static void Lock(void) { pthread_mutex_lock(&lock); }
    static void Unlock(void) { pthread_mutex_unlock(&lock); }
    static void Rest(void) { nanosleep(&(struct timespec){ 0, 30*1000*1000 }, NULL); }
#endif

// More tracks than ever fade at a time.
#define MOST 32
static Music kept[MOST];
static int count = 0;
static atomic_bool running = false, audible = true;
static float gain = 1.0f;

// A sixth of a second from all to nothing, at 48000 samples a second.
float NextGain(float now, bool heard)
{
    now += heard? 1.0f/8000 : -1.0f/8000;
    return (now < 0.0f)? 0.0f : (now > 1.0f)? 1.0f : now;
}

// Above seven tenths it bends instead of being cut off, so many sounds at once don't crackle.
static float Soft(float x)
{
    float over = fabsf(x) - 0.7f;
    return (over <= 0.0f)? x : copysignf(0.7f + 0.3f*tanhf(over/0.3f), x);
}

static void Ears(void *data, unsigned int frames)
{
    bool heard = atomic_load(&audible);
    float *to = data;
    for (unsigned int i = 0; i < frames; i++, to += 2)
    {
        gain = NextGain(gain, heard);
        to[0] = Soft(to[0])*gain;
        to[1] = Soft(to[1])*gain;
    }
}

static void Keep(void)
{
    while (atomic_load(&running))
    {
        Lock();
        for (int i = 0; i < count; i++) UpdateMusicStream(kept[i]);
        Unlock();
        Rest();
    }
}

#if defined(_WIN32)
static DWORD WINAPI Work(void *unused) { (void)unused; Keep(); return 0; }
#else
static void *Work(void *unused) { (void)unused; Keep(); return NULL; }
#endif

void OpenSound(void)
{
    InitAudioDevice();
    if (!IsAudioDeviceReady()) return;
    AttachAudioMixedProcessor(Ears);
    atomic_store(&running, true);
#if defined(_WIN32)
    keeper = CreateThread(NULL, 0, Work, NULL, 0, NULL);
    if (!keeper) atomic_store(&running, false);
#else
    if (pthread_create(&keeper, NULL, Work, NULL) != 0) atomic_store(&running, false);
#endif
}

// After the last track was dropped.
void CloseSound(void)
{
    if (atomic_exchange(&running, false))
    {
#if defined(_WIN32)
        WaitForSingleObject(keeper, INFINITE);
        CloseHandle(keeper);
#else
        pthread_join(keeper, NULL);
#endif
    }
    CloseAudioDevice();
}

void SetAudible(bool heard) { atomic_store(&audible, heard); }

// Plays a track until DropMusic. False if there are too many.
bool KeepMusic(Music music)
{
    Lock();
    bool fits = count < MOST;
    if (fits)
    {
        PlayMusicStream(music);
        kept[count++] = music;
    }
    Unlock();
    return fits;
}

void DropMusic(Music music)
{
    Lock();
    for (int i = 0; i < count; i++) if (kept[i].ctxData == music.ctxData) { kept[i] = kept[--count]; break; }
    UnloadMusicStream(music);
    Unlock();
}
