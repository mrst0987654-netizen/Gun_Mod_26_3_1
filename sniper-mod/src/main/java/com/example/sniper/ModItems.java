package com.example.sniper;

import java.util.function.Function;

import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;

public final class ModItems {
    public static final Item SNIPER   = gun("sniper",   GunStats.SNIPER,   Rarity.EPIC);
    public static final Item PISTOL   = gun("pistol",   GunStats.PISTOL,   Rarity.COMMON);
    public static final Item SHOTGUN  = gun("shotgun",  GunStats.SHOTGUN,  Rarity.UNCOMMON);
    public static final Item RIFLE    = gun("rifle",    GunStats.RIFLE,    Rarity.RARE);
    public static final Item RAILGUN  = gun("railgun",  GunStats.RAILGUN,  Rarity.EPIC);
    public static final Item MINIGUN  = gun("minigun",  GunStats.MINIGUN,  Rarity.EPIC);
    public static final Item RPG      = register("rpg", RpgItem::new, new Item.Properties().stacksTo(1).rarity(Rarity.EPIC));

    /** Eigener Creative-Tab "Sniper Waffen". */
    public static final ResourceKey<CreativeModeTab> WEAPON_TAB_KEY = ResourceKey.create(
            Registries.CREATIVE_MODE_TAB, Identifier.fromNamespaceAndPath(SniperMod.MOD_ID, "weapons"));

    public static final CreativeModeTab WEAPON_TAB = Registry.register(
            BuiltInRegistries.CREATIVE_MODE_TAB,
            WEAPON_TAB_KEY,
            FabricCreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.sniper.weapons"))
                    .icon(() -> new ItemStack(SNIPER))
                    .displayItems((parameters, output) -> {
                        output.accept(PISTOL);
                        output.accept(RIFLE);
                        output.accept(SHOTGUN);
                        output.accept(RAILGUN);
                        output.accept(SNIPER);
                        output.accept(MINIGUN);
                        output.accept(RPG);
                    })
                    .build());

    private ModItems() {
    }

    private static Item gun(String name, GunStats stats, Rarity rarity) {
        return register(name, props -> new GunItem(props, stats), new Item.Properties().stacksTo(1).rarity(rarity));
    }

    private static <T extends Item> T register(String name, Function<Item.Properties, T> factory, Item.Properties properties) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(SniperMod.MOD_ID, name));
        return Registry.register(BuiltInRegistries.ITEM, key, factory.apply(properties.setId(key)));
    }

    /** Laedt die Klasse (und damit alle statischen Felder) beim Start. */
    public static void init() {
    }
}
