/* CS326 Lab 3
   Blinking LED */

#include <stdio.h>
#include <unistd.h>
#include <lgpio.h>

#define LED 16
#define DELAY 1
#define CHIP 0          /* Open /dev/gpiochip0 */

int main(void)
{
   int handle = lgGpiochipOpen(CHIP);
   if (handle < 0) { 
      printf("lgGpiochipOpen failed: %s\n", lguErrorText(handle));
      return 1;
   }
   if (lgGpioClaimOutput(handle, 0, LED, 0) < 0) { 
      printf("Claiming output pin failed\n");
      return 1; 
   }
   
   while (1) {
      lgGpioWrite(handle, LED, 1); printf("LED ON \n"); sleep(DELAY);
      lgGpioWrite(handle, LED, 0); printf("LED OFF\n"); sleep(DELAY);
   }
   lgGpioFree(handle, LED);
   lgGpiochipClose(handle);
   return 0;
}
