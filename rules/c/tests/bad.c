#include <stdio.h>
int main(int argc, char **argv) {
    char buf[16];
    char password[64];
    // expect: c.unsafe-string-function
    strcpy(buf, argv[1]);
    // expect: c.format-string
    printf(argv[1]);
    // expect: c.memset-dead-store
    memset(password, 0, sizeof(password));
    return 0;
}
