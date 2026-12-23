package com.example.sniper;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.hurtingprojectile.LargeFireball;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * RPG: verschiesst exakt das Geschoss des Ghasts (LargeFireball, Explosionsstaerke 1).
 * Der Schaden (Direkttreffer + Explosion) kommt komplett aus Vanilla und ist damit identisch.
 * Das Geschoss wird nach {@link #MAX_RANGE} Bloecken Flugstrecke entfernt.
 */
public class RpgItem extends Item {
    /** Reichweite in Bloecken. */
    public static final double MAX_RANGE = 512.0D;
    /** Explosionsstaerke - 1 wie beim Ghast. */
    private static final int EXPLOSION_POWER = 1;
    /** Nachladezeit in Ticks (20 = 1 Sekunde). 0 = keine. */
    private static final int COOLDOWN_TICKS = 20;

    private record Tracked(LargeFireball fireball, Vec3 origin) {}

    /** Alle fliegenden RPG-Geschosse. Wird nur im Server-Thread benutzt. */
    private static final List<Tracked> ACTIVE = new ArrayList<>();

    public RpgItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (COOLDOWN_TICKS > 0 && player.getCooldowns().isOnCooldown(stack)) {
            return InteractionResult.FAIL;
        }
        if (level instanceof ServerLevel serverLevel) {
            Vec3 look = player.getLookAngle();
            Vec3 pos = player.getEyePosition().add(look.scale(1.5D)).add(0.0D, -0.12D, 0.0D);

            LargeFireball fireball = new LargeFireball(serverLevel, player, look, EXPLOSION_POWER);
            fireball.setPos(pos);
            serverLevel.addFreshEntity(fireball);
            ACTIVE.add(new Tracked(fireball, pos));

            serverLevel.playSound(null, player.getX(), player.getEyeY(), player.getZ(),
                    SoundEvents.GHAST_SHOOT, SoundSource.PLAYERS, 2.0F, 1.0F);
        }
        if (COOLDOWN_TICKS > 0) {
            player.getCooldowns().addCooldown(stack, COOLDOWN_TICKS);
        }
        return InteractionResult.SUCCESS;
    }

    /** Einmal pro Server-Tick: Geschosse entfernen, die zu weit geflogen sind. */
    public static void tick() {
        double maxSq = MAX_RANGE * MAX_RANGE;
        ACTIVE.removeIf(t -> {
            if (t.fireball().isRemoved()) {
                return true; // eingeschlagen oder sonst entfernt
            }
            if (t.fireball().position().distanceToSqr(t.origin()) > maxSq) {
                t.fireball().discard();
                return true;
            }
            return false;
        });
    }

    public static void clear() {
        ACTIVE.clear();
    }
}
