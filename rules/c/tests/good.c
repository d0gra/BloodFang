#include <stdio.h>
int main(int argc, char **argv) {
    char buf[16];
    char password[64];
    snprintf(buf, sizeof(buf), "%s", argv[1]);
    printf("%s\n", argv[1]);
    explicit_bzero(password, sizeof(password));
    return 0;
}
